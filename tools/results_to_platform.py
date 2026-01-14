import pandas as pd


def process_excel_template():
    # 1. 定义Excel文件路径和sheet名称
    excel_file = r"D:\20260113\模版修改.xlsx"
    sheet_case = "测试用例"
    sheet_step = "测试步骤"
    output_file = r"D:\20260113\模版修改_处理后.xlsx"  # 处理后的输出文件（避免覆盖原文件）

    try:
        # 2. 读取两个sheet的数据，保留所有列（openpyxl支持xlsx格式）
        df_case = pd.read_excel(excel_file, sheet_name=sheet_case, engine="openpyxl")
        df_step = pd.read_excel(excel_file, sheet_name=sheet_step, engine="openpyxl")

        # 3. 数据校验：检查必要列是否存在
        required_case_cols = ["用例ID", "结果"]
        required_step_cols = ["用例ID", "结果"]
        if not all(col in df_case.columns for col in required_case_cols):
            raise Exception(f"「测试用例」sheet缺少必要列，需包含：{required_case_cols}")
        if not all(col in df_step.columns for col in required_step_cols):
            raise Exception(f"「测试步骤」sheet缺少必要列，需包含：{required_step_cols}")

        # 4. 处理「测试步骤」中的空用例ID：沿用上方最近的非空用例ID
        # 方法：使用fillna的method='ffill'（forward fill，向前填充）
        # 先将空值（NaN/空字符串）统一处理为pd.NA，再向前填充
        df_step["用例ID"] = df_step["用例ID"].replace("", pd.NA)  # 空字符串转为pd.NA
        df_step["用例ID"] = df_step["用例ID"].fillna(method="ffill")  # 向前填充，沿用上方最近非空值

        # 5. 构建「测试用例」的用例ID-结果映射字典（提高匹配效率）
        # 去重：若存在重复用例ID，取最后一条记录的结果
        case_result_map = df_case.drop_duplicates(subset=["用例ID"], keep="last").set_index("用例ID")["结果"].to_dict()

        # 6. 为「测试步骤」的「结果」列赋值（根据用例ID匹配）
        # 用map方法匹配，未找到对应用例ID的保持原结果（或设为pd.NA）
        df_step["结果"] = df_step["用例ID"].map(case_result_map).fillna(df_step["结果"])

        # 7. 将处理后的数据写入新的Excel文件（保留两个sheet）
        with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
            df_case.to_excel(writer, sheet_name=sheet_case, index=False)
            df_step.to_excel(writer, sheet_name=sheet_step, index=False)

        print(f"数据处理完成！处理后的文件已保存为：{output_file}")
        print(f"「测试用例」共处理 {len(df_case)} 条记录")
        print(f"「测试步骤」共处理 {len(df_step)} 条记录")

    except FileNotFoundError:
        print(f"错误：未找到文件「{excel_file}」，请确认文件路径正确")
    except Exception as e:
        print(f"错误：处理过程中出现异常 - {str(e)}")


if __name__ == "__main__":
    process_excel_template()
