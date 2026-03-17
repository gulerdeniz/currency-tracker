import pandas as pd

class Report:
    def prepare_report_data(self, df: pd.DataFrame)-> tuple[pd.DataFrame, pd.DataFrame]:
        df["base_per_1"] = 1 / df["rate"]

        top10 = df.sort_values("base_per_1", ascending=False).head(10)
        bot10 = df.sort_values("base_per_1", ascending=True).head(10)

        return (top10, bot10)


    def create_report_file(self, df: pd.DataFrame, date: str, base: str):
        report_name = f"report_{date}_{base}.xlsx"
        top10, bot10 = self.prepare_report_data(df)
        with pd.ExcelWriter(report_name) as writer:
            top10.to_excel(writer, sheet_name="Top10_BasePer1", index=False)
            bot10.to_excel(writer, sheet_name="Bot10_BasePer1", index=False)
        return print("sheet is successfully created")