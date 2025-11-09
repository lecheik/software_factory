"""Technical agents for code analysis and modifications."""
import os
import glob
from typing import List, Dict
import difflib
import autogen

from .base import create_base_agent

class CodeAnalyzer:
    def __init__(self, llm_config):
        self.agent = create_base_agent(
            "Code_Analyzer",
            """Vous êtes un analyste de code expert. Votre rôle est de:
            - Analyser la structure du code existant
            - Identifier les composants réutilisables
            - Cartographier les dépendances
            - Suggérer des points d'extension
            Structurez vos réponses avec: [Code Map], [Reusable Components], [Dependencies], [Extension Points]""",
            llm_config
        )
        
    def analyze_project(self, project_path: str, file_patterns: List[str]) -> Dict:
        """Analyze project structure and dependencies."""
        files = []
        for pattern in file_patterns:
            files.extend(glob.glob(os.path.join(project_path, "**", pattern), recursive=True))
        
        code_map = {}
        for file in files:
            with open(file, 'r', encoding='utf-8') as f:
                code_map[file] = f.read()
        
        return {
            "files": files,
            "code_map": code_map
        }

class FeatureDesigner:
    def __init__(self, llm_config):
        self.agent = create_base_agent(
            "Feature_Designer",
            """Vous êtes un concepteur de fonctionnalités expert. Votre rôle est de:
            - Analyser l'intégration de nouvelles fonctionnalités
            - Identifier les modifications nécessaires
            - Définir les nouvelles interfaces
            - Proposer une stratégie d'implémentation
            Structurez vos réponses avec: [Changes Required], [New Interfaces], [Implementation Strategy]""",
            llm_config
        )

class CodeUpdater:
    def __init__(self, llm_config):
        self.agent = create_base_agent(
            "Code_Updater",
            """Vous êtes un expert en modification de code. Votre rôle est de:
            - Générer les modifications de code précises
            - Créer de nouveaux fichiers
            - Maintenir la cohérence du code
            - Assurer la qualité du code
            Structurez vos réponses avec: [File Changes], [New Files], [Quality Checks]""",
            llm_config
        )
    
    def generate_diff(self, original: str, modified: str, file_path: str) -> str:
        """Generate a unified diff between original and modified code."""
        diff = difflib.unified_diff(
            original.splitlines(keepends=True),
            modified.splitlines(keepends=True),
            fromfile=f'a/{file_path}',
            tofile=f'b/{file_path}'
        )
        return ''.join(diff)

class TestAgent:
    def __init__(self, llm_config):
        self.agent = create_base_agent(
            "Test_Agent",
            """Vous êtes un expert en tests logiciels. Votre rôle est de:
            - Créer des tests unitaires et d'intégration
            - Vérifier la régression
            - Assurer la couverture de code
            - Maintenir la qualité des tests
            Structurez vos réponses avec: [Test Cases], [Regression Tests], [Coverage Analysis]""",
            llm_config
        )