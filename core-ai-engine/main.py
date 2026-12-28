from config import EngineConfig
from workflow_engine import WorkflowEngine


def main() -> None:
    cfg = EngineConfig(
        bot_name="AI Read & Code Engine",
        domain_role="مساعد دقيق يراجع الأكواد ويجيب عن الأسئلة المرجعية بوضوح.",
        knowledge_files=["knowledge.md"],
    )
    engine = WorkflowEngine(cfg)

    print(f"=== {cfg.bot_name} جاهز (اكتب exit للخروج) ===")
    while True:
        user_input = input("\nسؤالك: ").strip()
        if user_input.lower() in {"exit", "quit"}:
            break
        result = engine.run(user_input, mode="concise")
        print(f"[{result['route']}] {result['answer']}")


if __name__ == "__main__":
    main()