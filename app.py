import streamlit as st
import json
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import random
import os

# -----------------------------
# Load KYC Database
# -----------------------------
with open("kyc_data.json", "r") as f:
    kyc_db = json.load(f)


# -----------------------------
# Generate Sanction Letter PDF
# -----------------------------
def generate_pdf(name, amount, tenure, credit_score, approved_amount):
    filename = "sanction_letter.pdf"
    c = canvas.Canvas(filename, pagesize=letter)

    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, 750, "Loan Sanction Letter")

    c.setFont("Helvetica", 12)
    c.drawString(50, 700, f"Dear {name},")
    c.drawString(50, 680, "Your loan request has been processed successfully.")
    c.drawString(50, 660, f"Approved Loan Amount: ₹{approved_amount}")
    c.drawString(50, 640, f"Tenure: {tenure} months")
    c.drawString(50, 620, f"Credit Score Considered: {credit_score}")
    c.drawString(50, 580, "Thank you for choosing FinBot!")

    c.save()
    return filename


# -----------------------------
# Mock Credit Score API
# -----------------------------
def get_credit_score(pan):
    return random.randint(550, 900)


# -----------------------------
# App UI
# -----------------------------
st.title("FinBot – AI Loan Assistant")

st.subheader("Step 1: Enter Loan Details")
loan_amount = st.number_input("Enter Loan Amount (₹)", min_value=10000)
loan_tenure = st.number_input("Enter Tenure (Months)", min_value=6)

st.subheader("Step 2: KYC Verification")
mobile = st.text_input("Enter Registered Mobile Number (Dummy: 9876543210)")

if st.button("Verify KYC"):
    if mobile in kyc_db:
        user = kyc_db[mobile]
        st.success("KYC Verified Successfully!")
        st.write("Name:", user["name"])
        st.write("PAN:", user["pan"])
        st.write("Address:", user["address"])

        st.session_state["kyc_pass"] = True
        st.session_state["user"] = user
    else:
        st.error("KYC Failed! User not found.")
        st.session_state["kyc_pass"] = False


# -----------------------------
# Step 3: Credit Score + Underwriting
# -----------------------------
if "kyc_pass" in st.session_state and st.session_state["kyc_pass"]:

    st.subheader("Step 3: Credit Score Check")

    if st.button("Fetch Credit Score"):
        user = st.session_state["user"]
        credit_score = get_credit_score(user["pan"])
        st.session_state["credit_score"] = credit_score

        st.info(f"Credit Score: {credit_score}")

        # Underwriting rules
        if credit_score < 650:
            st.error("Loan Rejected due to low credit score!")
            st.stop()

        preapproved = user["preapproved_amount"]

        if loan_amount <= preapproved:
            st.success("Pre-approved loan amount matched! Proceeding...")
            st.session_state["approved"] = loan_amount
        else:
            st.warning("Loan exceeds preapproved amount. Salary slip required.")
            st.session_state["approved"] = None


# -----------------------------
# Step 4: Salary Slip Upload (If needed)
# -----------------------------
if "approved" in st.session_state and st.session_state["approved"] is None:
    st.subheader("Upload Salary Slip (Dummy)")
    file = st.file_uploader("Upload Salary Slip")

    if file:
        st.success("Salary Slip Uploaded Successfully!")

        # Dummy salary extraction
        salary = random.randint(30000, 80000)
        st.write("Extracted Monthly Salary: ₹", salary)

        emi = loan_amount / loan_tenure * 1.1  # simple EMI logic

        if emi < (salary * 0.5):
            st.success("Loan Approved after underwriting check!")
            st.session_state["approved"] = loan_amount
        else:
            st.error("Loan Rejected. EMI exceeds 50% of income.")
            st.stop()


# -----------------------------
# Step 5: Generate Sanction Letter
# -----------------------------
if "approved" in st.session_state and st.session_state["approved"]:

    st.subheader("Generate Loan Sanction Letter")

    if st.button("Generate Letter"):
        user = st.session_state["user"]
        credit_score = st.session_state["credit_score"]
        approved_amount = st.session_state["approved"]

        pdf_file = generate_pdf(
            user["name"], loan_amount, loan_tenure, credit_score, approved_amount
        )

        with open(pdf_file, "rb") as f:
            st.download_button("Download Sanction Letter", f, file_name=pdf_file)

        st.success("Sanction Letter Generated Successfully!")
