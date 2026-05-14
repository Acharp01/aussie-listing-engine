# listing_agent.py

import streamlit as st
from openai import OpenAI
import base64
from PIL import Image
import io

# ---------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------

st.set_page_config(
    page_title="Aussie Listing-to-Social Engine",
    page_icon="🏢",
    layout="wide"
)

# ---------------------------------------------------
# APP HEADER
# ---------------------------------------------------

st.title("🏢 Aussie Listing-to-Social Engine")
st.write(
    "Upload an Australian property flyer or listing image to generate a complete AI-powered marketing suite."
)

# ---------------------------------------------------
# SIDEBAR - API & BRANDING
# ---------------------------------------------------

with st.sidebar:
    st.header("🔑 OpenAI Settings")

    api_key = st.text_input(
        "OpenAI API Key",
        type="password",
        placeholder="sk-..."
    )

    st.divider()

    st.header("👤 Agent Branding")

    agent_name = st.text_input(
        "Agent Name",
        placeholder="e.g. Amanda Basil"
    )

    agent_phone = st.text_input(
        "Contact Number",
        placeholder="e.g. 0404 138 546"
    )

    agency_name = st.text_input(
        "Agency Name",
        placeholder="e.g. Luxury Realty Group"
    )

    st.divider()

    st.caption(
        "Powered by GPT-4o-mini Vision"
    )

# ---------------------------------------------------
# IMAGE PROCESSING FUNCTION
# ---------------------------------------------------

def encode_image(uploaded_file):
    """
    Convert uploaded image to Base64 for OpenAI Vision.
    Supports JPG, JPEG, PNG.
    """
    try:
        image_bytes = uploaded_file.getvalue()
        encoded = base64.b64encode(image_bytes).decode("utf-8")
        return encoded

    except Exception as e:
        st.error(f"Image encoding failed: {e}")
        return None


# ---------------------------------------------------
# FILE UPLOADER
# ---------------------------------------------------

uploaded_file = st.file_uploader(
    "📤 Upload Property Flyer / Listing Image",
    type=["jpg", "jpeg", "png"]
)

# ---------------------------------------------------
# IMAGE PREVIEW
# ---------------------------------------------------

if uploaded_file:
    st.image(
        uploaded_file,
        caption="Uploaded Property Image",
        use_container_width=True
    )

# ---------------------------------------------------
# GENERATE BUTTON
# ---------------------------------------------------

generate_button = st.button("🚀 Generate Full Marketing Suite")

# ---------------------------------------------------
# MAIN LOGIC
# ---------------------------------------------------

if generate_button:

    # -----------------------------
    # VALIDATION
    # -----------------------------

    if not uploaded_file:
        st.warning("Please upload a property image first.")
        st.stop()

    if not api_key:
        st.warning("Please enter your OpenAI API Key.")
        st.stop()

    if not agent_name:
        st.warning("Please enter the Agent Name.")
        st.stop()

    if not agent_phone:
        st.warning("Please enter the Contact Number.")
        st.stop()

    # -----------------------------
    # START PROCESS
    # -----------------------------

    with st.spinner("🧠 Analyzing property details and generating marketing content..."):

        try:

            # -----------------------------
            # ENCODE IMAGE
            # -----------------------------

            base64_image = encode_image(uploaded_file)

            if not base64_image:
                st.stop()

            # -----------------------------
            # OPENAI CLIENT
            # -----------------------------

            client = OpenAI(api_key=api_key)

            # -----------------------------
            # SYSTEM PROMPT
            # -----------------------------

            system_prompt = f"""
You are an elite Australian Real Estate Marketing Director and Copywriter.

Your job is to analyze the uploaded Australian property flyer/listing image and generate a COMPLETE multi-platform marketing suite.

========================
CRITICAL EXTRACTION RULES
========================

1. You MUST extract:
- Street Number
- Street Name
- Suburb
- State
- 4-digit Australian Postcode

2. If the postcode is missing from the image:
You MUST intelligently determine the correct Australian postcode.

Examples:
- Blacktown = NSW 2148
- Adelaide = SA 5000
- Parramatta = NSW 2150

3. NEVER omit the postcode.

4. ALWAYS use the FULL address format:
[Street Number + Street Name + Suburb + STATE + POSTCODE]

Example:
63/130 Main Street, Blacktown NSW 2148

========================
MANDATORY CONSISTENCY RULE
========================

The FULL address including:
- Street
- Suburb
- State
- Postcode

MUST appear in EVERY section below.

========================
AGENT BRANDING
========================

Agent Name: {agent_name}
Agency Name: {agency_name}
Contact Number: {agent_phone}

========================
OUTPUT STRUCTURE
========================

Generate EXACTLY these 6 sections.

--------------------------------------------------
1. REALESTATE.COM.AU LISTING
--------------------------------------------------

Requirements:
- Headline MUST contain FULL address + price
- Include:
  - ✨ The Lifestyle
  - 📋 The Features
- Use Australian real estate tone
- Use emojis:
  🛌 🚿 🚗

--------------------------------------------------
2. DATABASE EMAIL
--------------------------------------------------

Requirements:
- Professional HTML-style email draft
- Include:
  - Subject line
  - Greeting
  - Body copy
  - CTA
- FULL address MUST appear prominently
- Include Agent + Agency branding

--------------------------------------------------
3. FACEBOOK POST
--------------------------------------------------

Requirements:
- Start with:
📍 JUST LISTED: [FULL ADDRESS]

- Community-focused tone
- Mention schools, lifestyle, parks, cafes if visible/inferred
- Include CTA
- Mention inspection info if available

--------------------------------------------------
4. INSTAGRAM CAPTION
--------------------------------------------------

Requirements:
- High-energy style
- Emoji rich
- Include FULL address
- Include hashtags
- Include CTA:
"DM for the Contract"

--------------------------------------------------
5. LINKEDIN POST
--------------------------------------------------

Requirements:
- Professional investor-focused tone
- Include bullet points
- Mention market opportunity
- Include FULL address

--------------------------------------------------
6. TIKTOK / REELS SCRIPT
--------------------------------------------------

Requirements:
- 30-second short-form video script
- Include:
  - Hook
  - Camera directions
  - Voiceover
  - CTA
- The voiceover MUST verbally speak the FULL address.

========================
FORMATTING RULES
========================

- Use clean markdown formatting
- Use headings
- Use bullet points where appropriate
- Keep formatting visually polished
- DO NOT skip sections
- DO NOT shorten the address
"""

            # -----------------------------
            # OPENAI REQUEST
            # -----------------------------

            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "Analyze this Australian property listing image and generate the full marketing suite."
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=3500,
                temperature=0.7
            )

            # -----------------------------
            # DISPLAY OUTPUT
            # -----------------------------

            st.success("✅ Marketing Suite Generated Successfully!")

            st.markdown("---")

            # FINAL REQUIRED DISPLAY METHOD
            st.markdown(response.choices[0].message.content)

        # ---------------------------------------------------
        # ERROR HANDLING
        # ---------------------------------------------------

        except Exception as e:

            error_message = str(e)

            if "api_key" in error_message.lower():
                st.error("❌ Invalid OpenAI API Key.")

            elif "rate limit" in error_message.lower():
                st.error("⚠️ OpenAI rate limit reached. Please try again shortly.")

            elif "insufficient_quota" in error_message.lower():
                st.error("⚠️ OpenAI quota exceeded. Please check billing.")

            else:
                st.error(f"❌ Something went wrong:\n\n{error_message}")