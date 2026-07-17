"""
Builds and holds all 6 tasks' trained models/data in memory for the life of
the FastAPI process. Each task's own package (from its sibling T1..T6
folder) is added to sys.path here, once, before any task module is imported.
"""
import logging
import sys
from pathlib import Path

logger = logging.getLogger(__name__)

DASHBOARD_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = DASHBOARD_ROOT.parent

for task_folder in ["T1", "T2", "T3", "T4", "T5", "T6"]:
    sys.path.insert(0, str(REPO_ROOT / task_folder))

from sklearn.model_selection import train_test_split

from intern_perf.data import generate_dataset as t1_generate_dataset
from intern_perf.models import FEATURE_COLUMNS as T1_FEATURE_COLUMNS, train_regressor as t1_train_regressor

from feedback_sentiment.data import generate_feedback as t2_generate_feedback
from feedback_sentiment.models import build_vectorizer as t2_build_vectorizer, train_sentiment_model as t2_train_sentiment_model

from learning_path.data import generate_courses as t3_generate_courses, generate_interns as t3_generate_interns, generate_interactions as t3_generate_interactions
from learning_path.matrix import build_engagement_matrix as t3_build_engagement_matrix
from learning_path.models import train_svd as t3_train_svd, reconstruct_predictions as t3_reconstruct_predictions

from interview_gen.question_bank import load_seed_question_bank as t4_load_seed_question_bank

from skill_gap.data import generate_interns as t5_generate_interns, INDUSTRY_ROLES as T5_INDUSTRY_ROLES
from skill_gap.vectorize import vectorize_interns_and_roles as t5_vectorize_interns_and_roles

from chatbot.knowledge_base import build_knowledge_base as t6_build_knowledge_base
from chatbot.embeddings import load_embedding_model as t6_load_embedding_model, embed_texts as t6_embed_texts


class AppState:
    """Holds every task's trained model(s) and reference data, built once at
    FastAPI startup and reused for every request."""

    def __init__(self):
        self.t1_rf_model = None
        self.t1_xgb_model = None

        self.t2_vectorizer = None
        self.t2_model = None

        self.t3_courses = None
        self.t3_interns = None
        self.t3_matrix = None
        self.t3_predicted = None

        self.t4_question_bank = None

        self.t5_interns = None
        self.t5_vectorizer = None
        self.t5_intern_vectors = None
        self.t5_role_vectors = None
        self.t5_role_names = None

        self.t6_knowledge_base = None
        self.t6_model = None
        self.t6_kb_vectors = None

        self._built = False

    def build(self):
        """Generate synthetic data and train every task's model(s) once.

        Each task's builder runs independently: if one task fails (e.g. a
        transient model download issue), the others still get built rather
        than the whole startup aborting.
        """
        if self._built:
            return

        builders = [
            ("T1", self._build_t1),
            ("T2", self._build_t2),
            ("T3", self._build_t3),
            ("T4", self._build_t4),
            ("T5", self._build_t5),
            ("T6", self._build_t6),
        ]
        for task_name, builder in builders:
            try:
                builder()
            except Exception:
                logger.exception(f"Failed to build state for {task_name}")

        self._built = True

    def _build_t1(self):
        df = t1_generate_dataset(n=300, seed=42)
        X = df[T1_FEATURE_COLUMNS]
        y = df["performance_score"]
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        self.t1_rf_model = t1_train_regressor("random_forest", X_train, y_train, seed=42)
        self.t1_xgb_model = t1_train_regressor("xgboost", X_train, y_train, seed=42)

    def _build_t2(self):
        df = t2_generate_feedback(n=350, seed=42)
        vectorizer = t2_build_vectorizer()
        model = t2_train_sentiment_model(df["feedback_text"], df["sentiment"], vectorizer, seed=42)
        self.t2_vectorizer = vectorizer
        self.t2_model = model

    def _build_t3(self):
        courses = t3_generate_courses(n_courses=40, seed=42)
        interns = t3_generate_interns(n_interns=150, seed=43)
        interactions = t3_generate_interactions(interns, courses, interactions_per_intern=30, seed=44)
        matrix = t3_build_engagement_matrix(interactions, interns, courses)
        svd = t3_train_svd(matrix, n_components=3, seed=42)
        predicted = t3_reconstruct_predictions(matrix, svd)

        self.t3_courses = courses
        self.t3_interns = interns
        self.t3_matrix = matrix
        self.t3_predicted = predicted

    def _build_t4(self):
        self.t4_question_bank = t4_load_seed_question_bank()

    def _build_t5(self):
        interns = t5_generate_interns(n_interns=150, seed=42)
        vectorizer, intern_vectors, role_vectors = t5_vectorize_interns_and_roles(interns, T5_INDUSTRY_ROLES)

        self.t5_interns = interns
        self.t5_vectorizer = vectorizer
        self.t5_intern_vectors = intern_vectors
        self.t5_role_vectors = role_vectors
        self.t5_role_names = list(T5_INDUSTRY_ROLES.keys())

    def _build_t6(self):
        knowledge_base = t6_build_knowledge_base()
        model = t6_load_embedding_model()
        kb_vectors = t6_embed_texts(model, list(knowledge_base["question"]))

        self.t6_knowledge_base = knowledge_base
        self.t6_model = model
        self.t6_kb_vectors = kb_vectors


app_state = AppState()
