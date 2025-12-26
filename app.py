import streamlit as st
from modules import upload, conversion, eda, viz, chatbot

st.set_page_config(page_title="Offline Data Assistant", layout="wide")

# Load local CSS
try:
    with open('assets/custom.css') as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
except Exception:
    st.markdown("""<style>
    .container { max-width: 1200px; margin: 0 auto; }
    .header { display:flex; align-items:center; gap:12px; }
    </style>""", unsafe_allow_html=True)

# App header
st.markdown("<div class='header'><h1>Offline Data Assistant</h1><div style='margin-left:auto;color:var(--muted)'>Offline • Rule-based</div></div>", unsafe_allow_html=True)


def _sidebar_quick_send():
    """Callback for the single-line quick send input in sidebar."""
    from modules.chatbot import _append_chat, _process_command
    msg = st.session_state.get('sidebar_quick', '')
    if msg:
        _append_chat('user', msg)
        _process_command(msg, container=st)
        st.session_state['sidebar_quick'] = ''
with st.sidebar:
    st.title("Navigation")
    page = st.radio("Navigate", ["Upload", "EDA", "Visualization", "Conversion", "Chatbot", "About"]) 
    st.markdown('---')
    st.subheader('Chat commands')
    st.markdown("- `show eda`\n- `plot correlation heatmap`\n- `create histogram of sales`\n- `group by city and sum(sales) as bar chart`\n- `plot latitude longitude map`")
    if st.button('Help (commands)', key='help_btn'):
        st.session_state['show_help'] = True
    st.markdown('---')

    # Chat widget (persistent)
    st.subheader('Quick chat')
    # initialize
    if 'chat_history' not in st.session_state:
        st.session_state['chat_history'] = []

    chat_input = st.text_area('Chat (multi-line; Ctrl/Cmd+Enter to send)', key='sidebar_chat_input')
    if st.button('Send', key='sidebar_send') and chat_input:
        from modules.chatbot import _append_chat, _process_command
        _append_chat('user', chat_input)
        _process_command(chat_input, container=st)
        st.session_state['sidebar_chat_input'] = ''

    # quick single-line input (press Enter to send)
    quick = st.text_input('Quick send (press Enter)', key='sidebar_quick', on_change=_sidebar_quick_send)

    # render small history
    from modules.chatbot import _render_chat_history
    _render_chat_history(container=st, max_messages=25)

    st.markdown('---')
    st.caption('Tip: Use the Chatbot page to run commands in natural language. All processing is offline and rule-based.')

    # add JS to allow Ctrl/Cmd+Enter anywhere to trigger the Send button in the sidebar
    st.markdown("""
    <script>
    document.addEventListener('keydown', function(e){
        if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
            const side = document.querySelector('aside');
            if (!side) return;
            const buttons = side.querySelectorAll('button');
            for (let b of buttons) {
                if (b.innerText && b.innerText.trim().toLowerCase() === 'send') {
                    b.click();
                    e.preventDefault();
                    break;
                }
            }
        }
    });
    </script>
    """, unsafe_allow_html=True)

if 'show_help' not in st.session_state:
    st.session_state['show_help'] = False

# Handle close via query param
params = st.experimental_get_query_params()
if params.get('close_help', [None])[0] == '1':
    st.session_state['show_help'] = False
    st.experimental_set_query_params({})

# Render help modal if requested
if st.session_state.get('show_help'):
        # Render modal with pre-converted HTML for better styling and interactivity
        # aria-labelledby and focusable attributes are added for accessibility
        st.markdown(
        """
        <div class="modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="help-modal-title">
          <div class="modal" role="document">
            <div class="modal-header">
              <h3 id="help-modal-title">Help & Commands</h3>
              <button id="close-help-btn" class="btn-close" aria-label="Close help">&times;</button>
            </div>
            <div class="modal-body" id="help-modal-body">""" + chatbot.get_help_html() + """</div>
            <div style="margin-top:12px;text-align:right"><button id="close-help-btn-bottom" class="btn">Close</button></div>
          </div>
        </div>
        <script>
        // Focus trap and keyboard accessibility for modal
        function trapFocus(modal) {
            const focusable = modal.querySelectorAll('button, [href], input, textarea, select, [tabindex]:not([tabindex="-1"])');
            if (!focusable.length) return;
            const first = focusable[0];
            const last = focusable[focusable.length-1];
            first.focus();
            function handleTab(e){
                if (e.key !== 'Tab') return;
                if (e.shiftKey) {
                    if (document.activeElement === first) { last.focus(); e.preventDefault(); }
                } else {
                    if (document.activeElement === last) { first.focus(); e.preventDefault(); }
                }
            }
            document.addEventListener('keydown', handleTab);
            // remove listener when modal is closed
            document.getElementById('close-help-btn').addEventListener('click', function(){ document.removeEventListener('keydown', handleTab); });
        }
        const modalRoot = document.querySelector('.modal');
        if (modalRoot) { trapFocus(modalRoot); }

        // Function to close modal by setting query param
        function closeHelpModal() {
            const url = new URL(window.location);
            url.searchParams.set('close_help', '1');
            window.location.href = url.toString();
        }

        // Close on Escape
        document.addEventListener('keydown', function(e){ if (e.key === 'Escape') { closeHelpModal(); }});

        // Close buttons
        document.getElementById('close-help-btn').addEventListener('click', closeHelpModal);
        document.getElementById('close-help-btn-bottom').addEventListener('click', closeHelpModal);

        // Click example buttons to autofill quick send input and close modal
        document.addEventListener('click', function(e){
            const t = e.target.closest('.help-example');
            if (t) {
                const cmd = t.getAttribute('data-cmd');
                const q = document.querySelector('input[aria-label="Quick send (press Enter)"]');
                if (q) { q.value = cmd; q.focus(); }
                closeHelpModal();
            }
        });
        </script>
        """, unsafe_allow_html=True)
        # also show the Streamlit close button so we can toggle session state
        if st.button('Close help', key='close_help'):
            st.session_state['show_help'] = False
        # Hidden button for JS to click
        st.markdown('<button id="js-close-help-btn" style="display:none;"></button>', unsafe_allow_html=True)
        if st.button('', key='js_close_help'):
            st.session_state['show_help'] = False
# keyboard shortcut to focus quick send with '/'
st.markdown("""
<script>
document.addEventListener('keydown', function(e){
    if (e.key === '/' && !e.ctrlKey && !e.metaKey && !e.altKey) {
        var active = document.activeElement;
        if (active && (active.tagName === 'INPUT' || active.tagName === 'TEXTAREA' || active.isContentEditable)) return;
        const q = document.querySelector('input[aria-label="Quick send (press Enter)"]');
        if (q) { q.focus(); e.preventDefault(); }
    }
});
</script>
""", unsafe_allow_html=True)

if 'df' not in st.session_state:
    st.session_state['df'] = None

if page == "Upload":
    upload.upload_page()
elif page == "EDA":
    eda.eda_page()
elif page == "Visualization":
    viz.viz_page()
elif page == "Conversion":
    conversion.conversion_page()
elif page == "Chatbot":
    chatbot.chatbot_page()
else:
    st.title("About")
    st.write("Offline, rule-based chatbot + Streamlit dashboard. Use the sidebar to navigate.")
