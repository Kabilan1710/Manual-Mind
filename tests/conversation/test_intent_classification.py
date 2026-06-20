from app.domains.chat.intent.intent_classifier import IntentClassifier


def test_intent_classifier_detects_troubleshooting():
    intent = IntentClassifier().classify("My device shows error E-10 and will not start")
    assert intent == "troubleshooting"

