import modules.chatbot as chatbot


def test_help_text_present():
    txt = chatbot.get_help_text()
    assert 'show eda' in txt.lower()
    assert 'press `/` to focus' in txt.lower() or 'press `/` to focus' in txt


def test_help_html_contains_buttons():
    html = chatbot.get_help_html()
    # expect at least one unordered list and code tags converted
    assert '<ul>' in html
    assert '<code>' in html
    # ensure example button markup present
    assert 'help-example' in html
