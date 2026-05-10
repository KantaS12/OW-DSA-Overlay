"""The card widget: topic line, question, four options, feedback area, hint footer.

The hint footer is rebuilt from the live Settings so when the user rebinds
keys it stays accurate — call refresh_hint() after they exit the settings panel.
"""
from PyQt6.QtWidgets import QFrame, QLabel, QVBoxLayout

CARD_QSS = """
QFrame#card {
    background-color: rgba(18, 18, 22, 235);
    border: 1px solid rgba(255, 255, 255, 35);
    border-radius: 14px;
}
QLabel { color: #e8e8ec; }
QLabel#topic       { color: #ff9b3d; font-size: 11px; font-weight: bold; letter-spacing: 2px; }
QLabel#question    { font-size: 15px; font-weight: 600; }
QLabel.option      { font-size: 13px; padding: 2px 0; }
QLabel#feedback    { font-size: 12px; }
QLabel#hint        { color: #888892; font-size: 10px; }
"""


class CardView(QFrame):
    def __init__(self, settings):
        super().__init__()
        self.settings = settings
        self.setObjectName("card")
        self.setStyleSheet(CARD_QSS)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 18, 22, 16)
        layout.setSpacing(6)

        self.topic_label = QLabel()
        self.topic_label.setObjectName("topic")

        self.question_label = QLabel()
        self.question_label.setObjectName("question")
        self.question_label.setWordWrap(True)

        self.option_labels = []
        for _ in range(4):
            lbl = QLabel()
            lbl.setProperty("class", "option")
            lbl.setWordWrap(True)
            self.option_labels.append(lbl)

        self.feedback_label = QLabel()
        self.feedback_label.setObjectName("feedback")
        self.feedback_label.setWordWrap(True)

        self.hint_label = QLabel(self._hint_text())
        self.hint_label.setObjectName("hint")
        self.hint_label.setWordWrap(True)

        layout.addWidget(self.topic_label)
        layout.addWidget(self.question_label)
        for lbl in self.option_labels:
            layout.addWidget(lbl)
        layout.addWidget(self.feedback_label)
        layout.addStretch()
        layout.addWidget(self.hint_label)

    # ----- public API -----
    def show_card(self, card: dict):
        self.topic_label.setText(card["topic"].upper().replace("_", " "))
        self.question_label.setText(card["question"])
        for i, lbl in enumerate(self.option_labels):
            if i < len(card["options"]):
                lbl.setText(f"  {i + 1}.  {card['options'][i]}")
                lbl.setStyleSheet("")
                lbl.setVisible(True)
            else:
                lbl.setVisible(False)
        self.feedback_label.setText("")
        self.feedback_label.setStyleSheet("")

    def show_feedback(self, card: dict, chosen: int, correct: bool):
        for i, lbl in enumerate(self.option_labels):
            if i >= len(card["options"]):
                continue
            if i == card["correct"]:
                lbl.setStyleSheet("color: #5dd47e; font-weight: bold;")
            elif i == chosen and not correct:
                lbl.setStyleSheet("color: #ff6b6b; font-weight: bold;")
            else:
                lbl.setStyleSheet("color: #6a6a72;")
        explanation = card.get("explanation", "")
        if correct:
            self.feedback_label.setText(f"✓  {explanation}")
            self.feedback_label.setStyleSheet("color: #5dd47e;")
        else:
            self.feedback_label.setText(f"✗  {explanation}")
            self.feedback_label.setStyleSheet("color: #ff8b8b;")

    def show_message(self, msg: str):
        self.topic_label.setText("")
        self.question_label.setText(msg)
        for lbl in self.option_labels:
            lbl.setText("")
            lbl.setStyleSheet("")
            lbl.setVisible(False)
        self.feedback_label.setText("")

    def refresh_hint(self):
        self.hint_label.setText(self._hint_text())

    def _hint_text(self) -> str:
        hk = self.settings.get_all_hotkeys()
        a1 = _pretty(hk.get("answer_1", ""))
        a4 = _pretty(hk.get("answer_4", ""))
        skip = _pretty(hk.get("skip", ""))
        dismiss = _pretty(hk.get("dismiss", ""))
        settings = _pretty(hk.get("settings", ""))
        return f"{a1}…{a4} answer  ·  {skip} skip  ·  {dismiss} hide  ·  {settings} settings"


def _pretty(combo: str) -> str:
    if not combo:
        return "—"
    return "+".join(p.capitalize() for p in combo.split("+"))
