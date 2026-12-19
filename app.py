


import streamlit as st
import pandas as pd
import plotly.express as px

from datetime import date, datetime

from database import (
    initialize_database,
    register_user,
    login_user,
    add_expense,
    get_expenses,
    update_expense,
    delete_expense,
    set_budget,
    get_budget
)


# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Personal Expense Tracker | By Jazzy",
    page_icon="💜",
    layout="wide",
    initial_sidebar_state="expanded"
)

initialize_database()


# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: #111323;
        color: #F5F5FA;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #191A30 0%, #242044 100%);
        border-right: 1px solid #34324F;
    }

    [data-testid="stSidebar"] * {
        color: #F5F5FA;
    }

    .brand {
        font-size: 25px;
        font-weight: 800;
        color: #FFFFFF;
        margin-bottom: 0;
    }

    .brand-sub {
        font-size: 12px;
        color: #B9A5FF;
        letter-spacing: 3px;
        font-weight: 600;
    }

    .hero {
        background: linear-gradient(120deg, #29214C, #47317B);
        padding: 28px;
        border-radius: 18px;
        border: 1px solid #5A478A;
        margin-bottom: 24px;
    }

    .hero h2 {
        color: white;
        margin-bottom: 5px;
    }

    .hero p {
        color: #D8D0EF;
        margin-bottom: 0;
    }

    div[data-testid="stMetric"] {
        background: #1D2037;
        border: 1px solid #343650;
        padding: 18px;
        border-radius: 14px;
    }

    div[data-testid="stMetricLabel"] {
        color: #B9BBD0;
    }

    div[data-testid="stMetricValue"] {
        color: #FFFFFF;
    }

    .section-title {
        font-size: 20px;
        font-weight: 700;
        color: #FFFFFF;
        margin-top: 12px;
        margin-bottom: 12px;
    }

    div.stButton > button {
        background: linear-gradient(90deg, #7955D9, #9876F2);
        color: white;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        min-height: 42px;
    }

    div.stButton > button:hover {
        background: #6846C5;
        color: white;
        border: none;
    }

    div[data-testid="stForm"] {
        background: #1B1D32;
        padding: 20px;
        border: 1px solid #353651;
        border-radius: 14px;
    }

    input, textarea {
        border-radius: 8px !important;
    }

    .stProgress > div > div > div > div {
        background-color: #9876F2;
    }

    .footer {
        text-align: center;
        color: #A5A5BA;
        padding: 20px;
        font-size: 12px;
    }

    hr {
        border-color: #343650;
    }
</style>
""", unsafe_allow_html=True)


# ---------------- HELPER FUNCTIONS ----------------

def format_inr(amount):
    amount = float(amount)
    integer_part, decimal_part = f"{amount:.2f}".split(".")

    if len(integer_part) > 3:
        last_three = integer_part[-3:]
        remaining = integer_part[:-3]
        parts = []

        while len(remaining) > 2:
            parts.insert(0, remaining[-2:])
            remaining = remaining[:-2]

        if remaining:
            parts.insert(0, remaining)

        integer_part = ",".join(parts) + "," + last_three

    return f"₹{integer_part}.{decimal_part}"


def parse_amount(value):
    return float(value.replace(",", "").replace("₹", "").strip())


def load_user_expenses():
    records = get_expenses(st.session_state.user["id"])

    columns = [
        "ID", "Amount", "Category", "Date",
        "Description", "Payment Method", "Expense Type"
    ]

    df = pd.DataFrame(records, columns=columns)

    if not df.empty:
        df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        df = df.dropna(subset=["Amount", "Date"])

    return df


# ---------------- SESSION STATE ----------------

if "user" not in st.session_state:
    st.session_state.user = None


# ---------------- LOGIN AND SIGNUP ----------------

if st.session_state.user is None:

    st.markdown("""
    <div style="
        max-width:700px;
        margin:25px auto 10px auto;
        text-align:center;
        padding:25px;
    ">
        <div style="font-size:48px;">💜</div>
        <h1 style="color:white;">Personal Expense Tracker</h1>
        <p style="color:#B9A5FF; letter-spacing:4px; font-weight:700;">
            BY JAZZY
        </p>
        <p style="color:#B9BBD0;">
            Take control of your money. Track smarter. Spend better.
        </p>
    </div>
    """, unsafe_allow_html=True)

    _, auth_col, _ = st.columns([1, 1.5, 1])

    with auth_col:

        auth_mode = st.radio(
            "Account",
            ["Login", "Create Account"],
            horizontal=True
        )

        if auth_mode == "Login":

            st.subheader("Welcome Back 👋")

            with st.form("login_form"):

                username = st.text_input(
                    "Username or Email",
                    placeholder="Enter your username or email"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password"
                )

                login_submit = st.form_submit_button(
                    "Login",
                    use_container_width=True
                )

                if login_submit:

                    if not username.strip() or not password:
                        st.error("Please enter both username and password.")

                    else:
                        user = login_user(username, password)

                        if user:
                            st.session_state.user = user
                            st.success("Login successful!")
                            st.rerun()

                        else:
                            st.error("Incorrect username/email or password.")

        else:

            st.subheader("Create Your Account ✨")

            with st.form("signup_form"):

                full_name = st.text_input("Full Name")
                new_username = st.text_input("Choose Username")
                email = st.text_input("Email Address")
                new_password = st.text_input(
                    "Create Password",
                    type="password"
                )
                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password"
                )

                signup_submit = st.form_submit_button(
                    "Create Account",
                    use_container_width=True
                )

                if signup_submit:

                    if not all([
                        full_name.strip(),
                        new_username.strip(),
                        email.strip(),
                        new_password,
                        confirm_password
                    ]):
                        st.error("Please fill in all fields.")

                    elif "@" not in email or "." not in email:
                        st.error("Please enter a valid email address.")

                    elif len(new_password) < 8:
                        st.error("Password must be at least 8 characters.")

                    elif new_password != confirm_password:
                        st.error("Passwords do not match.")

                    else:
                        success, message = register_user(
                            full_name,
                            new_username,
                            email,
                            new_password
                        )

                        if success:
                            st.success(message)
                            st.info("Please go to Login and sign in.")
                        else:
                            st.error(message)

    st.markdown("""
    <div class="footer">
        Personal Expense Tracker • Designed with 💜 by Jazzy
    </div>
    """, unsafe_allow_html=True)

    st.stop()


# ---------------- LOGGED-IN APPLICATION ----------------

user = st.session_state.user
user_id = user["id"]
df = load_user_expenses()


# ---------------- SIDEBAR NAVIGATION ----------------

with st.sidebar:

    st.markdown("""
    <div style="padding:15px 5px 20px 5px;">
        <div style="font-size:30px;">💜</div>
        <div class="brand">Expense Tracker</div>
        <div class="brand-sub">BY JAZZY</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("**MAIN MENU**")

    menu = st.radio(
        "Navigate",
        [
            "Dashboard",
            "Add Expense",
            "View Expenses",
            "Monthly Budget",
            "Analytics",
            "Reports"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("**YOUR ACCOUNT**")
    st.write(f"👤 {user['full_name']}")
    st.caption(user["email"])

    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.user = None
        st.rerun()

    st.markdown("""
    <div class="footer">
        Made with 💜 by Jazzy
    </div>
    """, unsafe_allow_html=True)


# ---------------- DASHBOARD ----------------

if menu == "Dashboard":

    now = datetime.today()
    current_month = now.strftime("%Y-%m")

    total = float(df["Amount"].sum()) if not df.empty else 0.0

    if not df.empty:
        monthly_df = df[
            df["Date"].dt.strftime("%Y-%m") == current_month
        ]
    else:
        monthly_df = df.copy()

    monthly_total = (
        float(monthly_df["Amount"].sum())
        if not monthly_df.empty else 0.0
    )

    average = float(df["Amount"].mean()) if not df.empty else 0.0
    highest = float(df["Amount"].max()) if not df.empty else 0.0

    current_budget = get_budget(user_id, current_month)
    remaining_budget = current_budget - monthly_total

    st.markdown(f"""
    <div class="hero">
        <h2>Welcome back, {user['full_name']}! 👋</h2>
        <p>Here's your personal financial overview.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("📊 Financial Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Expenses", format_inr(total))
    c2.metric("This Month", format_inr(monthly_total))
    c3.metric("Average Expense", format_inr(average))
    c4.metric("Highest Expense", format_inr(highest))

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("💜 Category-wise Spending")

        if not df.empty:
            category_data = (
                df.groupby("Category")["Amount"]
                .sum()
                .reset_index()
            )

            fig = px.pie(
                category_data,
                names="Category",
                values="Amount",
                hole=0.55,
                template="plotly_dark"
            )

            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(t=20, b=20, l=10, r=10)
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("Add expenses to see your category chart.")

    with right:
        st.subheader("📅 Monthly Spending")

        if not df.empty:
            monthly_data = df.copy()
            monthly_data["Month"] = (
                monthly_data["Date"].dt.strftime("%Y-%m")
            )

            monthly_data = (
                monthly_data.groupby("Month")["Amount"]
                .sum()
                .reset_index()
                .sort_values("Month")
                .tail(6)
            )

            fig = px.bar(
                monthly_data,
                x="Month",
                y="Amount",
                template="plotly_dark",
                text_auto=".2s"
            )

            fig.update_traces(marker_color="#9876F2")

            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(t=20, b=20, l=10, r=10)
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("Add expenses to see your monthly spending.")

    st.divider()

    st.subheader("🎯 Current Month Budget")

    if current_budget > 0:

        b1, b2, b3 = st.columns(3)

        b1.metric("Budget", format_inr(current_budget))
        b2.metric("Spent", format_inr(monthly_total))
        b3.metric("Remaining", format_inr(remaining_budget))

        percentage = monthly_total / current_budget

        st.progress(min(percentage, 1.0))
        st.caption(f"{percentage * 100:.1f}% of your budget used.")

        if percentage >= 1:
            st.error("You have exceeded your monthly budget.")
        elif percentage >= 0.8:
            st.warning("You have used 80% or more of your budget.")
        else:
            st.success("Your spending is within your budget.")

    else:
        st.info("No budget set for this month. Visit Monthly Budget to add one.")

    st.divider()

    st.subheader("🧾 Recent Transactions")

    if not df.empty:
        recent = df.head(5).copy()
        recent["Date"] = recent["Date"].dt.strftime("%d %b %Y")
        recent["Amount"] = recent["Amount"].apply(format_inr)

        st.dataframe(
            recent,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No transactions yet. Start by adding your first expense.")


# ---------------- ADD EXPENSE ----------------

elif menu == "Add Expense":

    st.title("➕ Add New Expense")
    st.write("Record your spending and keep your finances organised.")

    categories = [
        "Food", "Travel", "Shopping", "Bills",
        "Entertainment", "Health", "Education",
        "Groceries", "Rent", "Personal Care", "Other"
    ]

    payment_methods = [
        "UPI", "Cash", "Debit Card",
        "Credit Card", "Net Banking", "Other"
    ]

    with st.form("add_expense_form", clear_on_submit=True):

        amount_input = st.text_input(
            "Amount (₹)",
            placeholder="Example: 1,500 or 1,00,000"
        )

        category = st.selectbox("Category", categories)

        expense_date = st.date_input(
            "Expense Date",
            value=date.today()
        )

        payment_method = st.selectbox(
            "Payment Method",
            payment_methods
        )

        expense_type = st.selectbox(
            "Expense Type",
            ["Essential", "Non-essential"]
        )

        description = st.text_input(
            "Description",
            placeholder="Example: Lunch, groceries, bus ticket"
        )

        submitted = st.form_submit_button(
            "Save Expense",
            use_container_width=True
        )

        if submitted:

            try:
                amount = parse_amount(amount_input)

                if amount <= 0:
                    st.error("Amount must be greater than zero.")

                else:
                    add_expense(
                        user_id,
                        amount,
                        category,
                        expense_date.strftime("%Y-%m-%d"),
                        description,
                        payment_method,
                        expense_type
                    )

                    st.success("Expense added successfully!")
                    st.rerun()

            except (ValueError, AttributeError):
                st.error("Please enter a valid amount.")


# ---------------- VIEW AND EDIT EXPENSES ----------------

elif menu == "View Expenses":

    st.title("📋 Manage Your Expenses")
    st.write("Search, filter, edit and delete your transactions.")

    if df.empty:
        st.info("No expenses found. Add your first expense.")

    else:

        search = st.text_input(
            "🔍 Search by description or category"
        )

        categories = ["All"] + sorted(
            df["Category"].dropna().unique().tolist()
        )

        selected_category = st.selectbox(
            "Filter by Category",
            categories
        )

        filtered = df.copy()

        if search:
            filtered = filtered[
                filtered["Description"].fillna("").str.contains(
                    search, case=False
                )
                |
                filtered["Category"].str.contains(
                    search, case=False
                )
            ]

        if selected_category != "All":
            filtered = filtered[
                filtered["Category"] == selected_category
            ]

        display_df = filtered.copy()
        display_df["Date"] = display_df["Date"].dt.strftime("%Y-%m-%d")
        display_df["Amount"] = display_df["Amount"].apply(format_inr)

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("✏️ Edit or Delete an Expense")

        expense_ids = filtered["ID"].tolist()

        if expense_ids:

            selected_id = st.selectbox(
                "Select Expense ID",
                expense_ids
            )

            selected_row = filtered[
                filtered["ID"] == selected_id
            ].iloc[0]

            with st.form("edit_expense_form"):

                edit_amount = st.text_input(
                    "Amount (₹)",
                    value=f"{selected_row['Amount']:.2f}"
                )

                edit_category = st.selectbox(
                    "Category",
                    categories[1:],
                    index=categories[1:].index(
                        selected_row["Category"]
                    )
                )

                edit_date = st.date_input(
                    "Date",
                    value=selected_row["Date"].date()
                )

                edit_payment = st.selectbox(
                    "Payment Method",
                    [
                        "UPI", "Cash", "Debit Card",
                        "Credit Card", "Net Banking", "Other",
                        "Not specified"
                    ],
                    index=[
                        "UPI", "Cash", "Debit Card",
                        "Credit Card", "Net Banking", "Other",
                        "Not specified"
                    ].index(selected_row["Payment Method"])
                    if selected_row["Payment Method"] in [
                        "UPI", "Cash", "Debit Card",
                        "Credit Card", "Net Banking", "Other",
                        "Not specified"
                    ] else 0
                )

                edit_type = st.selectbox(
                    "Expense Type",
                    ["Essential", "Non-essential", "Not specified"],
                    index=(
                        ["Essential", "Non-essential", "Not specified"]
                        .index(selected_row["Expense Type"])
                        if selected_row["Expense Type"] in [
                            "Essential", "Non-essential", "Not specified"
                        ] else 0
                    )
                )

                edit_description = st.text_input(
                    "Description",
                    value=str(selected_row["Description"] or "")
                )

                update_submit = st.form_submit_button(
                    "Update Expense",
                    use_container_width=True
                )

                if update_submit:

                    try:
                        amount = parse_amount(edit_amount)

                        if amount <= 0:
                            st.error("Amount must be greater than zero.")

                        else:
                            updated = update_expense(
                                user_id,
                                selected_id,
                                amount,
                                edit_category,
                                edit_date.strftime("%Y-%m-%d"),
                                edit_description,
                                edit_payment,
                                edit_type
                            )

                            if updated:
                                st.success("Expense updated successfully!")
                                st.rerun()
                            else:
                                st.error("Expense could not be updated.")

                    except ValueError:
                        st.error("Please enter a valid amount.")

            if st.button(
                "🗑️ Delete Selected Expense",
                use_container_width=True
            ):
                deleted = delete_expense(user_id, selected_id)

                if deleted:
                    st.success("Expense deleted successfully!")
                    st.rerun()
                else:
                    st.error("Expense could not be deleted.")


# ---------------- MONTHLY BUDGET ----------------

elif menu == "Monthly Budget":

    st.title("🎯 Monthly Budget Management")
    st.write("Plan your spending and stay in control of your money.")

    current_month = datetime.today().strftime("%Y-%m")

    selected_month = st.text_input(
        "Select Month (YYYY-MM)",
        value=current_month
    )

    try:
        datetime.strptime(selected_month, "%Y-%m")
        valid_month = True
    except ValueError:
        valid_month = False

    if valid_month:

        budget = get_budget(user_id, selected_month)

        st.subheader("Set Your Budget")

        budget_input = st.text_input(
            "Monthly Budget (₹)",
            value=f"{budget:,.2f}" if budget > 0 else "",
            placeholder="Example: 1,00,000"
        )

        if st.button("Save Budget", use_container_width=True):

            try:
                new_budget = parse_amount(budget_input)

                if new_budget <= 0:
                    st.error("Budget must be greater than zero.")

                else:
                    set_budget(user_id, selected_month, new_budget)
                    st.success("Monthly budget saved!")
                    st.rerun()

            except ValueError:
                st.error("Please enter a valid budget amount.")

        st.divider()

        month_df = df[
            df["Date"].dt.strftime("%Y-%m") == selected_month
        ] if not df.empty else df.copy()

        spent = (
            float(month_df["Amount"].sum())
            if not month_df.empty else 0.0
        )

        if budget > 0:

            remaining = budget - spent
            percentage = spent / budget

            c1, c2, c3 = st.columns(3)

            c1.metric("Monthly Budget", format_inr(budget))
            c2.metric("Total Spent", format_inr(spent))
            c3.metric("Remaining", format_inr(remaining))

            st.subheader("📈 Budget Usage")

            st.progress(min(percentage, 1.0))
            st.write(f"**{percentage * 100:.1f}%** of your budget used.")

            if percentage >= 1:
                st.error("You have exceeded your budget!")
            elif percentage >= 0.8:
                st.warning("You have used most of your budget.")
            else:
                st.success("Your spending is within your budget.")

            st.subheader("💡 Spending Insight")

            if remaining >= 0:
                st.write(
                    f"You can spend another **{format_inr(remaining)}** "
                    "without exceeding your budget."
                )
            else:
                st.write(
                    f"You have exceeded your budget by "
                    f"**{format_inr(abs(remaining))}**."
                )

        else:
            st.info("Set a budget to view your monthly spending progress.")

    else:
        st.error("Please enter the month in YYYY-MM format.")


# ---------------- ANALYTICS ----------------

elif menu == "Analytics":

    st.title("📊 Spending Analytics")
    st.write("Understand your financial habits through visual insights.")

    if df.empty:
        st.info("Add expenses to generate analytics.")

    else:

        left, right = st.columns(2)

        with left:

            st.subheader("Category Analysis")

            category_data = (
                df.groupby("Category")["Amount"]
                .sum()
                .reset_index()
                .sort_values("Amount", ascending=False)
            )

            fig = px.bar(
                category_data,
                x="Category",
                y="Amount",
                color="Category",
                template="plotly_dark"
            )

            fig.update_layout(
                showlegend=False,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)"
            )

            st.plotly_chart(fig, use_container_width=True)

        with right:

            st.subheader("Payment Method Analysis")

            payment_data = (
                df.groupby("Payment Method")["Amount"]
                .sum()
                .reset_index()
            )

            fig = px.pie(
                payment_data,
                names="Payment Method",
                values="Amount",
                hole=0.5,
                template="plotly_dark"
            )

            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)"
            )

            st.plotly_chart(fig, use_container_width=True)

        st.divider()

        st.subheader("Essential vs Non-essential Spending")

        type_data = (
            df.groupby("Expense Type")["Amount"]
            .sum()
            .reset_index()
        )

        fig = px.pie(
            type_data,
            names="Expense Type",
            values="Amount",
            hole=0.5,
            template="plotly_dark"
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Monthly Spending Summary")

        monthly_data = df.copy()
        monthly_data["Month"] = (
            monthly_data["Date"].dt.strftime("%Y-%m")
        )

        monthly_summary = (
            monthly_data.groupby("Month")["Amount"]
            .sum()
            .reset_index()
            .sort_values("Month")
        )

        st.dataframe(
            monthly_summary,
            use_container_width=True,
            hide_index=True
        )


# ---------------- REPORTS ----------------

elif menu == "Reports":

    st.title("📁 Expense Reports")
    st.write("Download your personal expense records.")

    if df.empty:
        st.info("No expenses available to create a report.")

    else:

        report_month = st.selectbox(
            "Select Report Month",
            ["All Months"] + sorted(
                df["Date"].dt.strftime("%Y-%m").unique().tolist(),
                reverse=True
            )
        )

        report_df = df.copy()

        if report_month != "All Months":
            report_df = report_df[
                report_df["Date"].dt.strftime("%Y-%m") == report_month
            ]

        st.metric(
            "Total Report Spending",
            format_inr(report_df["Amount"].sum())
        )

        csv_df = report_df.copy()
        csv_df["Date"] = csv_df["Date"].dt.strftime("%Y-%m-%d")

        csv_data = csv_df.to_csv(index=False).encode("utf-8-sig")

        st.download_button(
            "⬇️ Download Expense Report (CSV)",
            data=csv_data,
            file_name=f"expense_report_{report_month.replace(' ', '_')}.csv",
            mime="text/csv",
            use_container_width=True
        )

        st.subheader("Report Preview")

        preview = report_df.copy()
        preview["Date"] = preview["Date"].dt.strftime("%Y-%m-%d")
        preview["Amount"] = preview["Amount"].apply(format_inr)

        st.dataframe(
            preview,
            use_container_width=True,
            hide_index=True
        )


# ---------------- FOOTER ----------------

st.markdown("""
<div class="footer">
    Personal Expense Tracker • By Jazzy 💜<br>
    Track your expenses. Understand your habits. Manage your money.
</div>
""", unsafe_allow_html=True)
