import streamlit as st
import pandas as pd
from backend import Backend
import datetime

# Database connection
# IMPORTANT: Replace with your actual database credentials
db_credentials = {
    "dbname": "finance_tracker",
    "user": "postgres",
    "password": "postgrespv",
    "host": "localhost",
    "port": 5432
}
backend = Backend(**db_credentials)

def app():
    st.set_page_config(layout="wide")
    st.title("💰 Financial Portfolio Tracker")

    # --- User Authentication ---
    st.sidebar.header("User Profile")
    username = st.sidebar.text_input("Enter your username:")
    if username:
        user_id = backend.get_user_id(username)
        if not user_id:
            user_id = backend.create_user(username)
            st.sidebar.success(f"New user '{username}' created with ID: {user_id}")
        st.sidebar.success(f"Logged in as: {username}")
        st.session_state.user_id = user_id
    else:
        st.sidebar.warning("Please enter a username.")
        st.session_state.user_id = None

    if st.session_state.user_id:
        # --- Asset Management ---
        st.header("Asset Management")
        with st.form("asset_form"):
            st.subheader("Add New Asset")
            col1, col2, col3 = st.columns(3)
            with col1:
                ticker = st.text_input("Ticker Symbol:")
                asset_class = st.selectbox("Asset Class:", ["Equity", "Fixed Income", "Crypto", "Other"])
            with col2:
                shares = st.number_input("Number of Shares:", min_value=0.01)
                cost_basis = st.number_input("Cost Basis per Share:", min_value=0.01)
            with col3:
                purchase_date = st.date_input("Purchase Date:", datetime.date.today())

            submitted = st.form_submit_button("Add Asset")
            if submitted and ticker and shares > 0 and cost_basis > 0:
                result = backend.create_asset(st.session_state.user_id, ticker, asset_class, shares, purchase_date, cost_basis)
                st.success(result)
        
        st.subheader("Current Portfolio")
        assets = backend.get_assets(st.session_state.user_id)
        if assets:
            df = pd.DataFrame(assets, columns=["Ticker", "Asset Class", "Shares", "Purchase Date", "Cost Basis"])
            st.dataframe(df)

            # --- CRUD operations (Update/Delete) ---
            st.subheader("Update or Delete an Asset")
            col1, col2 = st.columns(2)
            with col1:
                ticker_to_update = st.selectbox("Select Ticker to Update:", options=df["Ticker"])
                new_shares = st.number_input(f"New Shares for {ticker_to_update}:", min_value=0.01)
                new_cost_basis = st.number_input(f"New Cost Basis for {ticker_to_update}:", min_value=0.01)
                if st.button("Update Asset"):
                    result = backend.update_asset(st.session_state.user_id, ticker_to_update, ticker_to_update, new_shares, new_cost_basis)
                    st.success(result)
            with col2:
                ticker_to_delete = st.selectbox("Select Ticker to Delete:", options=df["Ticker"])
                if st.button("Delete Asset"):
                    result = backend.delete_asset(st.session_state.user_id, ticker_to_delete)
                    st.success(result)

        # --- Business Insights ---
        st.header("Business Insights")
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.subheader("Asset Counts")
            counts = backend.count_assets_by_class(st.session_state.user_id)
            for asset_class, count in counts:
                st.write(f"{asset_class}: {count}")

        with col2:
            st.subheader("Total Shares")
            shares_sums = backend.sum_shares_by_class(st.session_state.user_id)
            for asset_class, total in shares_sums:
                st.write(f"{asset_class}: {total:.2f}")

        with col3:
            st.subheader("Avg. Cost Basis")
            avg_costs = backend.avg_cost_basis_by_class(st.session_state.user_id)
            for asset_class, avg in avg_costs:
                st.write(f"{asset_class}: ${avg:.2f}")

        with col4:
            st.subheader("Min. Cost Basis")
            min_costs = backend.min_cost_basis_by_class(st.session_state.user_id)
            for asset_class, min_val in min_costs:
                st.write(f"{asset_class}: ${min_val:.2f}")

        with col5:
            st.subheader("Max. Cost Basis")
            max_costs = backend.max_cost_basis_by_class(st.session_state.user_id)
            for asset_class, max_val in max_costs:
                st.write(f"{asset_class}: ${max_val:.2f}")

if __name__ == "__main__":
    app()