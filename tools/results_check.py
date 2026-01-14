import pandas as pd


def process_excel_block_case_match():
    # 1. 定义Excel文件路径和sheet名称
    excel_file = r"D:\20260113\模版修改_处理后.xlsx"
    sheet_block = "阻塞"
    sheet_case = "测试用例"
    output_file = r"D:\20260113\模版修改_新增是否相同列.xlsx"  # 输出处理后的文件，避免覆盖原文件

    try:
        # 2. 读取两个sheet的数据，使用openpyxl引擎支持xlsx格式
        df_block = pd.read_excel(excel_file, sheet_name=sheet_block, engine="openpyxl")
        df_case = pd.read_excel(excel_file, sheet_name=sheet_case, engine="openpyxl")

        # 3. 数据校验：检查必要列「用例ID」是否存在
        required_col = "用例ID"
        if required_col not in df_block.columns:
            raise Exception(f"「{sheet_block}」sheet缺少必要列：{required_col}")
        if required_col not in df_case.columns:
            raise Exception(f"「{sheet_case}」sheet缺少必要列：{required_col}")

        # 4. 提取「测试用例」中的所有有效用例ID（去重，避免重复匹配）
        valid_case_ids = set(df_case[required_col].dropna().unique())

        # 5. 在「阻塞」sheet中新增「是否相同」列，标记匹配结果
        # 逻辑：若「阻塞」中的用例ID存在于「测试用例」的用例ID集合中，标记「是」，否则标记「否」
        # 先处理「阻塞」中的空值（NaN），空值直接标记「否」
        df_block["是否相同"] = df_block[required_col].apply(
            lambda x: "是" if (pd.notna(x) and x in valid_case_ids) else "否"
        )

        # 6. 将处理后的数据写入新Excel文件（保留所有原始sheet，仅更新「阻塞」sheet）
        # 先读取原Excel的所有sheet名称
        xl_file = pd.ExcelFile(excel_file, engine="openpyxl")
        all_sheets = xl_file.sheet_names

        with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
            for sheet in all_sheets:
                if sheet == sheet_block:
                    # 写入处理后的「阻塞」sheet（包含新增列）
                    df_block.to_excel(writer, sheet_name=sheet, index=False)
                else:
                    # 写入其他未修改的sheet，保持原数据不变
                    df_other = pd.read_excel(excel_file, sheet_name=sheet, engine="openpyxl")
                    df_other.to_excel(writer, sheet_name=sheet, index=False)

        print(f"数据处理完成！处理后的文件已保存为：{output_file}")
        print(f"「{sheet_block}」sheet共处理 {len(df_block)} 条记录，已新增「是否相同」列")
        print(f"匹配成功（标记「是」）的记录数：{len(df_block[df_block['是否相同'] == '是'])}")
        print(f"匹配失败（标记「否」）的记录数：{len(df_block[df_block['是否相同'] == '否'])}")

    except FileNotFoundError:
        print(f"错误：未找到文件「{excel_file}」，请确认文件路径正确")
    except Exception as e:
        print(f"错误：处理过程中出现异常 - {str(e)}")


if __name__ == "__main__":
    process_excel_block_case_match()