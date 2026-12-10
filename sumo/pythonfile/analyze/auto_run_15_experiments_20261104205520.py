import os
import subprocess
import xml.etree.ElementTree as ET
from datetime import datetime

month_str = datetime.now().strftime("%Y%m")  # 例如 '202611'
RESULT_DIR = rf"E:\Sumo\result\{month_str}"
import pandas as pd

# ================= 路径配置 =================
SUMO_HOME = r"C:\Program Files (x86)\SUMO"
SUMO_BIN = os.path.join(SUMO_HOME, "bin")
SUMO_TOOLS = os.path.join(SUMO_HOME, "tools")
os.environ["PATH"] = SUMO_BIN + os.pathsep + os.environ.get("PATH", "")
os.environ["SUMO_HOME"] = SUMO_HOME

NET_FILE = r"E:\Sumo\data\net\nc_changbei-20261104194137.net.xml"
BASE_ROU_DIR = r"E:\Sumo\data\rou"
BASE_CFG = r"E:\Sumo\cfg\nc_changbei.sumocfg"
RESULT_DIR = r"E:\Sumo\result\202610"
os.makedirs(RESULT_DIR, exist_ok=True)

# ================= 实验参数矩阵（修改后） =================
durations = [1800, 3600, 7200]
periods = [2.0, 5.0, 10.0, 15.0, 30.0]  # 去掉了0.1，0.5，1.0，增加了5.0，10.0，15.0和30.0


def run_batch_experiments():
    for dur in durations:
        for p in periods:
            exp_name = f"dur{dur}_p{str(p).replace('.', '')}"
            print(f"🚀 正在运行实验: {exp_name}...")

            # ---------- 1. 生成原始 trip 文件（raw trips）----------
            raw_trip_file = os.path.join(
                BASE_ROU_DIR, f"nc_changbei_{exp_name}_raw.trips.xml"
            )
            cmd_trip = (
                f'python "{SUMO_TOOLS}\\randomTrips.py" '
                f'-n "{NET_FILE}" -o "{raw_trip_file}" -b 0 -e {dur} -p {p} '
                f"--validate "  # 关闭连通性检查，让所有trip生成
                #f"--fringe-factor max "  # 强制从边缘出发/到达
                #f"--allow-fringe "  # 允许使用离开网络的边缘
                f"--min-distance 100 "  # 最小出行距离100米
                #f"--junction-taz "  # 使用节点作为起终点（可选，可改善连通性）
                #f"--no-warnings "  # 关闭警告信息
                f"--maxtries 10 "  # 最大尝试次数10 
            )
            subprocess.run(cmd_trip, shell=True, check=True)

            # ---------- 2. 用 duarouter 计算实际路径，生成 .rou.xml ----------
            final_rou_file = os.path.join(
                BASE_ROU_DIR, f"nc_changbei_{exp_name}.rou.xml"
            )
            cmd_dua = (
                f'"{os.path.join(SUMO_BIN, "duarouter.exe")}" '
                f'-n "{NET_FILE}" -r "{raw_trip_file}" -o "{final_rou_file}" '
                f"--remove-loops "  # 去除路径中的环
                f"--ignore-errors "  # 忽略无法路由的错误，继续处理其他车辆
                
            )
            result_dua = subprocess.run(cmd_dua, shell=True, check=False, capture_output=True, text=True)
            print("--- DUAROUTER 输出 ---")
            print(result_dua.stdout)
            if result_dua.stderr:
                print("⚠️ DUAROUTER 报错信息:\n", result_dua.stderr)
            #subprocess.run(cmd_dua, shell=True, check=True)

            # ---------- 3. 动态修改 .cfg 文件 ----------
            tree = ET.parse(BASE_CFG)
            root = tree.getroot()

            net_file_abs = os.path.abspath(NET_FILE)
            rou_file_abs = os.path.abspath(
                final_rou_file
            )  # 引用经过duarouter处理后的路由文件
            tripinfo_abs = os.path.abspath(
                os.path.join(RESULT_DIR, f"tripinfo_{exp_name}.xml")
            )

            for child in root:
                if child.tag == "input":
                    for sub in child:
                        if sub.tag == "net-file":
                            sub.set("value", net_file_abs)
                        elif sub.tag == "route-files":
                            sub.set("value", rou_file_abs)
                elif child.tag == "time":
                    for sub in child:
                        if sub.tag == "end":
                            sub.set("value", str(dur + 1000))
                elif child.tag == "output":
                    # 查找或创建 tripinfo-output
                    found_tripinfo = False
                    for sub in child:
                        if sub.tag == "tripinfo-output":
                            sub.set("value", tripinfo_abs)
                            found_tripinfo = True
                    if not found_tripinfo:
                        new_elem = ET.SubElement(child, "tripinfo-output")
                        new_elem.set("value", tripinfo_abs)



            temp_cfg = os.path.join(RESULT_DIR, f"temp_{exp_name}.sumocfg")
            tree.write(temp_cfg)
            # ---------- 【新增】防错校验：检查路由文件是否生成且有效 ----------
            if not os.path.exists(final_rou_file) or os.path.getsize(final_rou_file) < 50:
                print(f"❌ 警告: 路由文件生成失败或为空！跳过实验 {exp_name}。")
                continue

            # ---------- 4. 运行仿真 ----------
            sumo_exe = os.path.join(SUMO_BIN, "sumo.exe")
            cmd_sumo = (
                f'"{sumo_exe}" -c "{temp_cfg}" '
                f"--ignore-route-errors "
                f"--time-to-teleport 60 "  # 缩短传送等待时间
                f"--tripinfo-output.write-unfinished "  # 即使未完成也输出数据
                f"--no-warnings "
            )
            subprocess.run(cmd_sumo, shell=True, check=True)

            # ---------- 5. 解析 tripinfo.xml 并保存为 CSV ----------
            xml_path = os.path.join(RESULT_DIR, f"tripinfo_{exp_name}.xml")
            csv_path = os.path.join(RESULT_DIR, f"tripinfo_{exp_name}.csv")

            if os.path.exists(xml_path):
                records = []
                xtree = ET.parse(xml_path)
                xroot = xtree.getroot()
                for trip in xroot.findall("tripinfo"):
                    records.append(trip.attrib)

                if records:
                    df = pd.DataFrame(records)
                    num_cols = ["duration", "waitingTime", "timeLoss", "routeLength"]
                    for col in num_cols:
                        if col in df.columns:
                            df[col] = pd.to_numeric(df[col], errors="coerce")
                    df.to_csv(csv_path, index=False, encoding="utf-8-sig")
                    print(f"✅ 实验 {exp_name} 完成，数据已保存至 {csv_path}")
                else:
                    print(f"⚠️ 实验 {exp_name} 未生成车辆数据")
            else:
                print(f"❌ 未找到输出文件: {xml_path}")


if __name__ == "__main__":
    run_batch_experiments()
