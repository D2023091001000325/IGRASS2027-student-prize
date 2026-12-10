import os
import subprocess
import xml.etree.ElementTree as ET

import pandas as pd

# ================= 路径配置 =================
SUMO_HOME = r"E:\Sumo\SUMO"  # 确保这个路径下有 bin 和 tools
SUMO_BIN = os.path.join(SUMO_HOME, "bin")
SUMO_TOOLS = os.path.join(SUMO_HOME, "tools")

# 将 SUMO 加入环境变量（防止系统找不到 sumo.exe）
os.environ["PATH"] = SUMO_BIN + os.pathsep + os.environ.get("PATH", "")
os.environ["SUMO_HOME"] = SUMO_HOME

NET_FILE = r"E:\Sumo\data\net\nc_changbei.net.xml"
BASE_ROU_DIR = r"E:\Sumo\data\rou"
BASE_CFG = r"E:\Sumo\cfg\nc_changbei.sumocfg"
RESULT_DIR = r"E:\Sumo\result\202610"
os.makedirs(RESULT_DIR, exist_ok=True)

# ================= 实验参数矩阵 =================
durations = [1800, 3600, 7200]
periods = [0.1, 0.5, 1.0, 2.0]


def run_batch_experiments():
    for dur in durations:
        for p in periods:
            exp_name = f"dur{dur}_p{p}".replace(".", "")
            print(f"🚀 正在运行实验: {exp_name}...")

            # 1. 生成车流文件
            rou_file = os.path.join(BASE_ROU_DIR, f"nc_changbei_{exp_name}.rou.xml")
            cmd_trip = (
                f'python "{SUMO_TOOLS}\\randomTrips.py" '
                f'-n "{NET_FILE}" -o "{rou_file}" -b 0 -e {dur} -p {p} '
                f"--validate"
            )
            subprocess.run(cmd_trip, shell=True, check=True)

            # 2. 动态修改 .cfg 文件（关键修复：强制使用绝对路径）
            tree = ET.parse(BASE_CFG)
            root = tree.getroot()

            # 获取所有路径的绝对形式
            net_file_abs = os.path.abspath(NET_FILE)
            rou_file_abs = os.path.abspath(rou_file)
            tripinfo_abs = os.path.abspath(
                os.path.join(RESULT_DIR, f"tripinfo_{exp_name}.xml")
            )

            for child in root:
                if child.tag == "input":
                    for sub in child:
                        if sub.tag == "net-file":
                            sub.set("value", net_file_abs)  # 强制绝对路径
                        elif sub.tag == "route-files":
                            sub.set("value", rou_file_abs)  # 强制绝对路径
                elif child.tag == "time":
                    for sub in child:
                        if sub.tag == "end":
                            sub.set("value", str(dur + 500))
                elif child.tag == "output":
                    for sub in child:
                        if sub.tag == "tripinfo-output":
                            sub.set("value", tripinfo_abs)  # 强制绝对路径

            temp_cfg = os.path.join(RESULT_DIR, f"temp_{exp_name}.sumocfg")
            tree.write(temp_cfg)

            # 3. 运行仿真（使用完整路径调用 sumo.exe，避免 PATH 问题）
            sumo_exe = os.path.join(SUMO_BIN, "sumo.exe")
            cmd_sumo = f'"{sumo_exe}" -c "{temp_cfg}" --ignore-route-errors'
            subprocess.run(cmd_sumo, shell=True, check=True)

            # 4. 解析 tripinfo.xml 并保存为 CSV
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
