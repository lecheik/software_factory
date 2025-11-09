"""Software Factory main application with Streamlit interface."""
import os
import subprocess
import sys
from typing import List, Dict
import streamlit as st
import autogen

# Install required packages
def install(package):
    subprocess.check_call([sys.executable, "-m", "pip", "install", package])

required_packages = ["pyautogen", "streamlit", "openai"]
for pkg in required_packages:
    try:
        __import__(pkg.split('[')[0])
    except ImportError:
        install(pkg)

from agents.base import create_user_proxy
from agents.business import create_business_agents
from agents.technical import CodeAnalyzer, FeatureDesigner, CodeUpdater, TestAgent

# LLM Configuration
llm_config = {
    "model": "gpt-4",
    "temperature": 0.7
}

class SoftwareFactory:
    def __init__(self, project_path: str):
        self.project_path = project_path
        self.llm_config = llm_config
        
        # Initialize agents
        self.business_agents = create_business_agents(llm_config)
        self.technical_agents = {
            "code_analyzer": CodeAnalyzer(llm_config),
            "feature_designer": FeatureDesigner(llm_config),
            "code_updater": CodeUpdater(llm_config),
            "test_agent": TestAgent(llm_config)
        }
        self.user_proxy = create_user_proxy()

    def analyze_existing_code(self, file_patterns: List[str]) -> Dict:
        """Analyze existing codebase."""
        return self.technical_agents["code_analyzer"].analyze_project(
            self.project_path, 
            file_patterns
        )

    def process_feature_request(self, feature_spec: Dict) -> Dict:
        """Process a new feature request through all agents."""
        results = {}
        
        # Initial analysis chain
        results["analysis"] = autogen.initiate_chats(
            [
                {
                    "sender": self.user_proxy,
                    "recipient": self.business_agents["product_owner"],
                    "message": str(feature_spec),
                    "summary_method": "reflection_with_llm",
                    "max_turns": 3
                },
                {
                    "sender": self.user_proxy,
                    "recipient": self.business_agents["architect"],
                    "message": "Based on PO analysis, provide architecture recommendations",
                    "summary_method": "reflection_with_llm",
                    "max_turns": 3
                }
            ]
        )

        # Technical implementation chain
        code_map = self.analyze_existing_code(["*.py", "*.js", "*.ts"])
        
        results["implementation"] = autogen.initiate_chats(
            [
                {
                    "sender": self.user_proxy,
                    "recipient": self.technical_agents["feature_designer"].agent,
                    "message": f"Design implementation based on architecture and existing code: {code_map}",
                    "summary_method": "reflection_with_llm",
                    "max_turns": 3
                },
                {
                    "sender": self.user_proxy,
                    "recipient": self.technical_agents["code_updater"].agent,
                    "message": "Generate required code changes",
                    "summary_method": "reflection_with_llm",
                    "max_turns": 3
                },
                {
                    "sender": self.user_proxy,
                    "recipient": self.technical_agents["test_agent"].agent,
                    "message": "Create/update tests for the changes",
                    "summary_method": "reflection_with_llm",
                    "max_turns": 3
                }
            ]
        )

        # Final review chain
        results["review"] = autogen.initiate_chats(
            [
                {
                    "sender": self.user_proxy,
                    "recipient": self.business_agents["qa_lead"],
                    "message": "Review implementation and test plan",
                    "summary_method": "reflection_with_llm",
                    "max_turns": 3
                },
                {
                    "sender": self.user_proxy,
                    "recipient": self.business_agents["devops"],
                    "message": "Provide deployment and monitoring plan",
                    "summary_method": "reflection_with_llm",
                    "max_turns": 3
                },
                {
                    "sender": self.user_proxy,
                    "recipient": self.business_agents["tech_writer"],
                    "message": "Create documentation for the feature",
                    "summary_method": "reflection_with_llm",
                    "max_turns": 3
                },
                {
                    "sender": self.user_proxy,
                    "recipient": self.business_agents["orchestrator"],
                    "message": "Provide final synthesis and next steps",
                    "summary_method": "reflection_with_llm",
                    "max_turns": 3
                }
            ]
        )
        
        return results

def main():
    st.title("🏭 Software Factory - Feature Design")
    
    # Project path selection
    project_path = st.text_input(
        "Chemin du projet",
        value=os.getcwd(),
        help="Chemin absolu vers le dossier du projet"
    )

    # Feature specification form
    with st.form("feature_form"):
        feature_name = st.text_input("Nom de la fonctionnalité")
        feature_description = st.text_area("Description détaillée")
        priority = st.selectbox("Priorité", ["Haute", "Moyenne", "Basse"])
        tech_stack = st.multiselect(
            "Stack technique",
            ["Python", "JavaScript", "React", "Node.js", "Docker", "AWS", "Azure"]
        )
        is_enhancement = st.checkbox(
            "Modification d'une fonctionnalité existante?",
            help="Cochez si cette fonctionnalité modifie du code existant"
        )
        if is_enhancement:
            affected_files = st.text_area(
                "Fichiers affectés",
                help="Liste des fichiers qui seront modifiés (un par ligne)"
            )
        constraints = st.text_area("Contraintes particulières")
        submitted = st.form_submit_button("Lancer l'analyse")

    if submitted:
        # Create feature specification
        feature_spec = {
            "name": feature_name,
            "description": feature_description,
            "priority": priority,
            "tech_stack": tech_stack,
            "is_enhancement": is_enhancement,
            "affected_files": affected_files.split('\n') if is_enhancement else [],
            "constraints": constraints
        }

        # Initialize and run factory
        factory = SoftwareFactory(project_path)
        
        with st.spinner("⚙️ Les agents analysent votre demande..."):
            results = factory.process_feature_request(feature_spec)

        # Display results in tabs
        tabs = st.tabs([
            "Product Owner",
            "Architecture",
            "Code Analysis",
            "Implementation",
            "Tests",
            "QA",
            "DevOps",
            "Documentation",
            "Synthesis"
        ])

        # Populate tabs with results
        with tabs[0]:
            st.markdown(results["analysis"][0].chat_history[-1]["content"])
        with tabs[1]:
            st.markdown(results["analysis"][1].chat_history[-1]["content"])
        with tabs[2]:
            st.markdown(results["implementation"][0].chat_history[-1]["content"])
        with tabs[3]:
            st.markdown(results["implementation"][1].chat_history[-1]["content"])
            if feature_spec["is_enhancement"]:
                st.subheader("Diffs proposés")
                for file in feature_spec["affected_files"]:
                    if os.path.exists(os.path.join(project_path, file)):
                        st.code(
                            results["implementation"][1].chat_history[-1]["content"],
                            language="diff"
                        )
        with tabs[4]:
            st.markdown(results["implementation"][2].chat_history[-1]["content"])
        with tabs[5]:
            st.markdown(results["review"][0].chat_history[-1]["content"])
        with tabs[6]:
            st.markdown(results["review"][1].chat_history[-1]["content"])
        with tabs[7]:
            st.markdown(results["review"][2].chat_history[-1]["content"])
        with tabs[8]:
            st.markdown(results["review"][3].chat_history[-1]["content"])

if __name__ == "__main__":
    main()