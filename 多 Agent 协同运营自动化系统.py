from langgraph.graph import StateGraph, END
from typing import TypedDict, Dict, List
import random
from datetime import datetime


# ===================== 1. 定义系统全局状态（多Agent共享数据） =====================
class OperationState(TypedDict):
    """多Agent协同的共享状态：所有Agent都可以读写这些数据"""
    # 监控数据
    monitor_data: Dict
    # 异常标记
    has_anomaly: bool
    # 优化建议
    optimize_suggestion: str
    # 最终报表
    final_report: str


# ===================== 2. 定义四大智能Agent =====================

def data_monitor_agent(state: OperationState):
    """
    Agent 1：运营数据监控Agent
    功能：模拟获取实时运营数据，检测指标异常
    """
    print("📊 【数据监控Agent】正在获取今日运营数据...")

    # 模拟真实运营数据（可替换为数据库/API真实数据）
    today_data = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "article_read": random.randint(800, 3000),  # 文章阅读量
        "conversion_rate": round(random.uniform(1.2, 5.8), 2),  # 转化率
        "new_fans": random.randint(50, 500),  # 新增粉丝
        "target_read": 2000,  # 目标阅读量
        "target_conversion": 3.0  # 目标转化率
    }

    # 异常检测逻辑
    has_anomaly = (today_data["article_read"] < today_data["target_read"]) or \
                  (today_data["conversion_rate"] < today_data["target_conversion"])

    print(f"✅ 数据获取完成：阅读量{today_data['article_read']}，转化率{today_data['conversion_rate']}%")
    if has_anomaly:
        print("⚠️  检测到运营数据异常！")
    else:
        print("✅ 数据正常，无异常")

    # 更新共享状态
    return {
        "monitor_data": today_data,
        "has_anomaly": has_anomaly
    }


def content_optimize_agent(state: OperationState):
    """
    Agent 2：内容优化Agent
    功能：根据数据异常，自动生成内容优化建议
    """
    print("\n✍️ 【内容优化Agent】正在生成优化方案...")
    data = state["monitor_data"]

    # 针对性生成优化建议
    suggestion = ""
    if data["article_read"] < data["target_read"]:
        suggestion += f"1. 阅读量不达标（当前{data['article_read']}，目标{data['target_read']}）：优化标题关键词、增加发布时段；\n"
    if data["conversion_rate"] < data["target_conversion"]:
        suggestion += f"2. 转化率偏低（当前{data['conversion_rate']}%，目标{data['target_conversion']}%）：优化商品详情页、增加限时福利；\n"
    suggestion += "3. 粉丝增长正常，维持现有互动策略即可。"

    print("✅ 优化方案生成完成")
    # 更新共享状态
    return {"optimize_suggestion": suggestion}


def report_generate_agent(state: OperationState):
    """
    Agent 3：运营报表生成Agent
    功能：整合数据+建议，生成标准化自动化报表
    """
    print("\n📑 【报表生成Agent】正在生成运营日报...")
    data = state["monitor_data"]
    suggestion = state["optimize_suggestion"]

    # 生成格式化报表
    report = f"""
    ==================== 运营自动化日报 {data['date']} ====================
    📊 核心数据：
    文章阅读量：{data['article_read']} | 目标：{data['target_read']}
    转化率：{data['conversion_rate']}% | 目标：{data['target_conversion']}%
    新增粉丝：{data['new_fans']}

    🚨 异常状态：{"存在异常" if state['has_anomaly'] else "正常"}
    💡 优化建议：
    {suggestion}
    ====================================================================
    """

    print("✅ 报表生成完成！")
    # 更新共享状态
    return {"final_report": report}


def scheduler_agent(state: OperationState):
    """
    Agent 4：调度中心Agent
    功能：总控流程，判断是否需要执行优化
    """
    print("\n🔄 【调度中心Agent】任务调度中...")
    return {}


# ===================== 3. 构建多Agent协同工作流 =====================
def build_operation_workflow():
    """构建Agent协同流程图"""
    workflow = StateGraph(OperationState)

    # 1. 添加所有Agent节点
    workflow.add_node("scheduler", scheduler_agent)
    workflow.add_node("data_monitor", data_monitor_agent)
    workflow.add_node("content_optimize", content_optimize_agent)
    workflow.add_node("report_generate", report_generate_agent)

    # 2. 定义执行流程（核心：多Agent协同逻辑）
    workflow.set_entry_point("scheduler")  # 入口：调度中心
    workflow.add_edge("scheduler", "data_monitor")  # 调度→数据监控

    # 3. 条件分支：有异常则优化，无异常直接生成报表
    def decide_optimize(state: OperationState):
        return "content_optimize" if state["has_anomaly"] else "report_generate"

    workflow.add_conditional_edges(
        "data_monitor",
        decide_optimize,
        {
            "content_optimize": "content_optimize",
            "report_generate": "report_generate"
        }
    )

    workflow.add_edge("content_optimize", "report_generate")  # 优化→报表
    workflow.add_edge("report_generate", END)  # 报表→结束

    # 编译工作流
    return workflow.compile()


# ===================== 4. 启动系统（主程序） =====================
if __name__ == "__main__":
    print("🚀 启动 多Agent协同运营自动化系统")
    print("=" * 60)

    # 初始化系统
    app = build_operation_workflow()

    # 初始状态
    initial_state = {
        "monitor_data": {},
        "has_anomaly": False,
        "optimize_suggestion": "",
        "final_report": ""
    }

    # 运行多Agent协同系统
    result = app.invoke(initial_state)

    # 输出最终报表
    print("\n🎉 系统执行完成，最终运营报表：")
    print(result["final_report"])