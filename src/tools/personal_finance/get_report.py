from datetime import datetime, timedelta
import pandas as pd
from smolagents import Tool
from .utils import load_transactions


class GetReportTool(Tool):
    name = "get_report"
    description = """
    Generates a spending report for a specific period, grouped by category or payment method.
    Supports periods like 'this_month', 'last_week', '2026-06', or date ranges.
    """
    inputs = {
        "period": {
            "type": "string",
            "description": "Period: 'this_month', 'last_month', 'this_week', 'last_week', or YYYY-MM format"
        },
        "group_by": {
            "type": "string",
            "nullable": True,
            "description": "Field to group by: 'category' (default) or 'payment_method'"
        }
    }
    output_type = "string"

    def _parse_period(self, period: str) -> tuple:
        """
        Parses period string into start_date and end_date.
        
        Returns:
            (start_date, end_date) as datetime objects
        """
        now = datetime.now()
        
        if period == "this_month":
            start_date = datetime(now.year, now.month, 1)
            if now.month == 12:
                end_date = datetime(now.year + 1, 1, 1) - timedelta(days=1)
            else:
                end_date = datetime(now.year, now.month + 1, 1) - timedelta(days=1)
        
        elif period == "last_month":
            if now.month == 1:
                start_date = datetime(now.year - 1, 12, 1)
                end_date = datetime(now.year - 1, 12, 31)
            else:
                start_date = datetime(now.year, now.month - 1, 1)
                end_date = datetime(now.year, now.month, 1) - timedelta(days=1)
        
        elif period == "this_week":
            start_date = now - timedelta(days=now.weekday())
            end_date = now
        
        elif period == "last_week":
            start_date = now - timedelta(days=now.weekday() + 7)
            end_date = now - timedelta(days=now.weekday() + 1)
        
        elif len(period) == 7 and period[4] == "-":
            year, month = map(int, period.split("-"))
            start_date = datetime(year, month, 1)
            if month == 12:
                end_date = datetime(year + 1, 1, 1) - timedelta(days=1)
            else:
                end_date = datetime(year, month + 1, 1) - timedelta(days=1)
        
        else:
            raise ValueError(f"Invalid period format: {period}")
        
        return start_date, end_date

    def forward(self, period: str, group_by: str = None) -> str:
        """
        Generates spending report.
        
        Args:
            period: Period specification
            group_by: Grouping field (default: category)
            
        Returns:
            Formatted text report with totals and breakdowns
        """
        df = load_transactions()
        
        if df.empty:
            return f"No transactions found for period: {period}"
        
        start_date, end_date = self._parse_period(period)
        
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df = df[(df["timestamp"] >= start_date) & (df["timestamp"] <= end_date)]
        
        if df.empty:
            return f"No transactions found for period: {period}"
        
        group_by = group_by or "category"
        if group_by not in df.columns:
            return f"Invalid group_by field: {group_by}"
        
        df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
        grouped = df.groupby(group_by)["amount"].sum().sort_values(ascending=False)
        
        total = grouped.sum()
        
        report_lines = [
            f"Report for {period}:",
            f"Total spent: R$ {total:,.2f}",
            "",
            f"Breakdown by {group_by}:"
        ]
        
        for name, amount in grouped.items():
            percentage = (amount / total * 100) if total > 0 else 0
            report_lines.append(f"  • {name}: R$ {amount:,.2f} ({percentage:.1f}%)")
        
        return "\n".join(report_lines)
