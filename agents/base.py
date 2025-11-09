"""Base agent configuration and common utilities."""
import autogen

def create_base_agent(name, system_message, llm_config):
    """Create a base agent with common configuration."""
    return autogen.AssistantAgent(
        name=name,
        llm_config=llm_config,
        system_message=system_message
    )

def create_user_proxy(work_dir="workspace"):
    """Create a user proxy agent for automated interactions."""
    return autogen.UserProxyAgent(
        name="User_Proxy",
        human_input_mode="NEVER",
        max_consecutive_auto_reply=3,
        is_termination_msg=lambda x: x.get("content", "").rstrip().endswith("TERMINATE"),
        code_execution_config={
            "work_dir": work_dir,
            "use_docker": False,
        }
    )