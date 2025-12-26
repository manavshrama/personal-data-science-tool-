import modules.chatbot as chatbot


def test_help_html_has_title_and_buttons():
    html = chatbot.get_help_html()
    assert 'help' in html.lower()
    assert '<button' in html or 'help-example' in html
    # simple check that code tags present
    assert '<code>' in html
