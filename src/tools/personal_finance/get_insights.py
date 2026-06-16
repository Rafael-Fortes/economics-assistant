from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from smolagents import Tool
from .utils import load_transactions


class GetInsightsTool(Tool):
    name = "get_insights"
    description = """
    Analyzes spending patterns and provides insights.
    Supports: top_categories, spending_trends, unusual_spending, recommendations, daily_avg.
    """
    inputs = {
        "insight_types": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Types of insights: top_categories, spending_trends, unusual_spending, recommendations, daily_avg"
        }
    }
    output_type = "string"

    def _top_categories(self, df: pd.DataFrame) -> str:
        """Returns top spending categories."""
        if df.empty:
            return "No data available for category analysis."
        
        grouped = df.groupby("category")["amount"].sum().sort_values(ascending=False)
        total = grouped.sum()
        
        lines = ["Top spending categories:"]
        for i, (category, amount) in enumerate(grouped.head(5).items(), 1):
            percentage = (amount / total * 100) if total > 0 else 0
            lines.append(f"  {i}. {category}: R$ {amount:,.2f} ({percentage:.1f}%)")
        
        return "\n".join(lines)

    def _spending_trends(self, df: pd.DataFrame) -> str:
        """Compares current month vs previous month."""
        if df.empty:
            return "Not enough data for trend analysis."
        
        now = datetime.now()
        current_month_start = datetime(now.year, now.month, 1)
        
        if now.month == 1:
            previous_month_start = datetime(now.year - 1, 12, 1)
            current_month_start_prev = datetime(now.year, 1, 1)
        else:
            previous_month_start = datetime(now.year, now.month - 1, 1)
            current_month_start_prev = current_month_start
        
        current_month = df[df["timestamp"] >= current_month_start]["amount"].sum()
        previous_month = df[(df["timestamp"] >= previous_month_start) & 
                           (df["timestamp"] < current_month_start_prev)]["amount"].sum()
        
        if previous_month == 0:
            return f"Current month spending: R$ {current_month:,.2f} (no previous month data for comparison)"
        
        change = ((current_month - previous_month) / previous_month) * 100
        direction = "increased" if change > 0 else "decreased"
        
        return f"Spending {direction} by {abs(change):.1f}% (Current: R$ {current_month:,.2f}, Previous: R$ {previous_month:,.2f})"

    def _unusual_spending(self, df: pd.DataFrame) -> str:
        """Detects transactions above 2 standard deviations."""
        if df.empty or len(df) < 3:
            return "Not enough data for unusual spending detection."
        
        unusual = []
        for category in df["category"].unique():
            cat_data = df[df["category"] == category]["amount"]
            if len(cat_data) < 2:
                continue
            
            mean = cat_data.mean()
            std = cat_data.std()
            
            if std == 0:
                continue
            
            outliers = cat_data[cat_data > mean + 2 * std]
            if not outliers.empty:
                for amount in outliers:
                    unusual.append(f"  • {category}: R$ {amount:,.2f} (avg: R$ {mean:,.2f})")
        
        if not unusual:
            return "No unusual spending detected."
        
        return "Unusual transactions detected:\n" + "\n".join(unusual)

    def _recommendations(self, df: pd.DataFrame) -> str:
        """Suggests categories to review based on spending volume."""
        if df.empty:
            return "Not enough data for recommendations."
        
        grouped = df.groupby("category")["amount"].sum().sort_values(ascending=False)
        total = grouped.sum()
        
        top_2 = grouped.head(2)
        lines = ["Recommendations:"]
        
        for category, amount in top_2.items():
            percentage = (amount / total * 100) if total > 0 else 0
            if percentage > 30:
                lines.append(f"  • Consider reviewing spending in {category} ({percentage:.1f}% of total)")
        
        if len(lines) == 1:
            lines.append("  • Your spending is well-balanced across categories.")
        
        return "\n".join(lines)

    def _daily_avg(self, df: pd.DataFrame) -> str:
        """Calculates daily/weekly/monthly averages."""
        if df.empty:
            return "Not enough data for averages."
        
        total = df["amount"].sum()
        
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        days = (df["timestamp"].max() - df["timestamp"].min()).days + 1
        
        daily_avg = total / days if days > 0 else 0
        weekly_avg = daily_avg * 7
        monthly_avg = daily_avg * 30
        
        return (f"Spending averages:\n"
                f"  • Daily: R$ {daily_avg:,.2f}\n"
                f"  • Weekly: R$ {weekly_avg:,.2f}\n"
                f"  • Monthly: R$ {monthly_avg:,.2f}")

    def forward(self, insight_types: list) -> str:
        """
        Generates requested insights.
        
        Args:
            insight_types: List of insight types to generate
            
        Returns:
            Formatted text with all requested insights
        """
        df = load_transactions()
        
        if df.empty:
            return "No transactions available for analysis."
        
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
        
        insights = []
        
        for insight_type in insight_types:
            if insight_type == "top_categories":
                insights.append(self._top_categories(df))
            elif insight_type == "spending_trends":
                insights.append(self._spending_trends(df))
            elif insight_type == "unusual_spending":
                insights.append(self._unusual_spending(df))
            elif insight_type == "recommendations":
                insights.append(self._recommendations(df))
            elif insight_type == "daily_avg":
                insights.append(self._daily_avg(df))
            else:
                insights.append(f"Unknown insight type: {insight_type}")
        
        return "\n\n".join(insights)
