from sqlalchemy import text

from app.database import SessionLocal


class AnalyticsService:

    def get_execution_analytics(self) -> dict:

        query = text("""
            SELECT
                tool_name,
                COUNT(*) AS total_executions,
                SUM(CASE WHEN status = 'success'
                    THEN 1 ELSE 0 END) AS successful,
                SUM(CASE WHEN status = 'failed'
                    THEN 1 ELSE 0 END) AS failed,
                SUM(CASE WHEN status = 'cancelled'
                    THEN 1 ELSE 0 END) AS cancelled,
                AVG(execution_time_ms) AS avg_time,
                MIN(execution_time_ms) AS min_time,
                MAX(execution_time_ms) AS max_time,
                SUM(execution_time_ms) AS total_time
            FROM tool_executions
            WHERE tool_name NOT IN (
                'demo_tool',
                'demo_failure',
                'get_execution_analytics'
            )
            GROUP BY tool_name
            ORDER BY total_executions DESC, tool_name
        """)

        with SessionLocal() as session:

            results = session.execute(query).mappings().all()

        if not results:
            return {
                "total_executions": 0,
                "message": "No execution records available",
                "tool_statistics": []
            }

        statistics = []

        total_executions = 0
        total_success = 0
        total_failed = 0
        total_cancelled = 0
        total_time = 0.0

        for row in results:

            count = int(row["total_executions"])
            successful = int(row["successful"])
            failed = int(row["failed"])
            cancelled = int(row["cancelled"])

            total_executions += count
            total_success += successful
            total_failed += failed
            total_cancelled += cancelled
            total_time += float(row["total_time"])

            statistics.append({
                "tool_name": row["tool_name"],
                "total_executions": count,
                "successful": successful,
                "failed": failed,
                "cancelled": cancelled,
                "success_rate": round(
                    successful / count * 100, 2
                ),
                "average_time_ms": round(
                    float(row["avg_time"]), 2
                ),
                "minimum_time_ms": round(
                    float(row["min_time"]), 2
                ),
                "maximum_time_ms": round(
                    float(row["max_time"]), 2
                )
            })

        fastest_tool = min(
            statistics,
            key=lambda item: item["average_time_ms"]
        )

        slowest_tool = max(
            statistics,
            key=lambda item: item["average_time_ms"]
        )

        highest_usage = max(
            item["total_executions"]
            for item in statistics
        )

        most_used_tools = [
            item["tool_name"]
            for item in statistics
            if item["total_executions"] == highest_usage
        ]

        return {
            "total_tools_used": len(statistics),
            "total_executions": total_executions,
            "successful_executions": total_success,
            "failed_executions": total_failed,
            "cancelled_executions": total_cancelled,
            "overall_success_rate": round(
                total_success / total_executions * 100, 2
            ),
            "average_execution_time_ms": round(
                total_time / total_executions, 2
            ),
            "most_used_tools": most_used_tools,
            "fastest_tool": fastest_tool["tool_name"],
            "slowest_tool": slowest_tool["tool_name"],
            "tool_statistics": statistics
        }
