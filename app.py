# app.py
# import streamlit as st
# from analyzer import ingest_url, extract_features, simple_trust_score, confidence_band, explain, verdict

# st.set_page_config(page_title="AI Trust Analyzer", page_icon="🛡️", layout="centered")

# st.title("AI-Driven Fake News & Trust Analysis")
# st.write("Paste a news article URL to get a Trust Score, explanations, and a verdict.")

# url = st.text_input("Article URL", placeholder="https://example.com/news/story")

# if st.button("Analyze") and url:
#     try:
#         article = ingest_url(url)
#         if not article["text"].strip():
#             st.warning("Could not extract article text. Try a different URL.")
#         else:
#             features = extract_features(article)
#             score = simple_trust_score(features)
#             band = confidence_band(features)
#             reasons = explain(features)
#             v = verdict(score)

#             st.subheader("Result")
#             st.metric(label="Trust Score", value=f"{score}", delta=f"±{band}")
#             st.write(f"**Verdict:** {v}")

#             st.subheader("Top reasons")
#             for r in reasons:
#                 st.write(f"- **{r['label']}:** {r['impact']}")

#             st.subheader("Article info")
#             st.write(f"**Title:** {article['title']}")
#             st.write(f"**Language:** {article['language']}")
#             st.write("**Snippet:**")
#             st.code(article["text"][:500] + ("..." if len(article["text"]) > 500 else ""))

#     except Exception as e:
#         st.error(f"Error: {e}")


# app.py
import streamlit as st
from analyzer import ingest_url, extract_features, simple_trust_score, confidence_band, explain, verdict

st.set_page_config(page_title="AI Trust Analyzer", page_icon="🧠", layout="centered")
st.title("AI-Driven Fake News & Trust Analysis")
st.write("Paste a news article URL to get a Trust Score, explanations, and a verdict.")

url = st.text_input("Article URL", placeholder="https://example.com/news/story")

if st.button("Analyze") and url:
    try:
        article = ingest_url(url)
        if not article["text"].strip():
            st.warning("Could not extract article text. Try a different URL.")
        else:
            features = extract_features(article)
            score = simple_trust_score(features)
            band = confidence_band(features)
            reasons = explain(features)
            v = verdict(score)

            st.subheader("Result")
            st.metric(label="Trust Score", value=f"{score}", delta=f"±{band}")
            st.write(f"**Verdict:** {v}")

            st.subheader("Top reasons")
            for r in reasons:
                st.write(f"- **{r['label']}:** {r['impact']}")

            st.subheader("Article info")
            st.write(f"**Title:** {article['title']}")
            st.write(f"**Language:** {article['language']}")
            st.write("**Snippet:**")
            st.code(article["text"][:500] + ("..." if len(article["text"]) > 500 else ""))

    except Exception as e:
        st.error(f"Error: {e}")