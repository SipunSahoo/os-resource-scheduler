import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from monitor import get_system_stats, get_process_list
from controller import kill_process, restart_process, auto_optimize
from predictor import predict_future_usage
import time
from plyer import notification

st.set_page_config(page_title="SchedLogic Simulator", layout="wide")

# Sidebar
st.sidebar.title("SchedLogic Simulator")
st.sidebar.markdown("ProactiveOS System Monitoring & Prediction")

# Sidebar navigation
page = st.sidebar.radio("Navigation", ["System Monitor", "Usage Prediction"])

# Initialize session state for data storage
if 'cpu_data' not in st.session_state:
    st.session_state.cpu_data = []
if 'memory_data' not in st.session_state:
    st.session_state.memory_data = []
if 'disk_data' not in st.session_state:
    st.session_state.disk_data = []

# Main app based on sidebar selection
if page == "System Monitor":
    st.title("System Monitor Dashboard")

    # Tabs for System Monitor
    tab1, tab2, tab4 = st.tabs(["Dashboard", "Processes", "Alerts"])

    with tab1:
        st.header("Real-time System Metrics")

        # Refresh button
        if st.button("Refresh Data"):
            # Get current system stats
            stats = get_system_stats()

            # Update data for charts
            st.session_state.cpu_data.append({'time': stats['timestamp'], 'cpu': stats['cpu']})
            st.session_state.memory_data.append({'time': stats['timestamp'], 'memory': stats['memory']})
            st.session_state.disk_data.append({'time': stats['timestamp'], 'disk': stats['disk']})

            # Keep only last 50 data points for performance
            if len(st.session_state.cpu_data) > 50:
                st.session_state.cpu_data = st.session_state.cpu_data[-50:]
                st.session_state.memory_data = st.session_state.memory_data[-50:]
                st.session_state.disk_data = st.session_state.disk_data[-50:]

            st.rerun()

        # Display current data if available
        if st.session_state.cpu_data:
            latest_cpu = st.session_state.cpu_data[-1]
            latest_memory = st.session_state.memory_data[-1] if st.session_state.memory_data else {'memory': 0.0}
            latest_disk = st.session_state.disk_data[-1] if st.session_state.disk_data else {'disk': 0.0}

            # CPU chart
            cpu_df = pd.DataFrame(st.session_state.cpu_data)
            fig_cpu = go.Figure()
            fig_cpu.add_trace(go.Scatter(x=cpu_df['time'], y=cpu_df['cpu'], mode='lines', name='CPU'))
            fig_cpu.update_layout(title="CPU Usage Over Time", xaxis_title="Time", yaxis_title="CPU %")
            st.plotly_chart(fig_cpu)

            # Memory chart
            memory_df = pd.DataFrame(st.session_state.memory_data)
            fig_mem = go.Figure()
            fig_mem.add_trace(go.Scatter(x=memory_df['time'], y=memory_df['memory'], mode='lines', name='Memory'))
            fig_mem.update_layout(title="Memory Usage Over Time", xaxis_title="Time", yaxis_title="Memory %")
            st.plotly_chart(fig_mem)

            # Disk chart
            disk_df = pd.DataFrame(st.session_state.disk_data)
            fig_disk = go.Figure()
            fig_disk.add_trace(go.Scatter(x=disk_df['time'], y=disk_df['disk'], mode='lines', name='Disk'))
            fig_disk.update_layout(title="Disk Usage Over Time", xaxis_title="Time", yaxis_title="Disk %")
            st.plotly_chart(fig_disk)

            # Current metrics
            col1, col2, col3 = st.columns(3)
            col1.metric("CPU Usage", f"{latest_cpu['cpu']:.1f}%")
            col2.metric("Memory Usage", f"{latest_memory['memory']:.1f}%")
            col3.metric("Disk Usage", f"{latest_disk['disk']:.1f}%")
        else:
            st.write("Click 'Refresh Data' to load system metrics.")

    with tab2:
        st.header("Process Management")

        # Get process list
        processes_df = get_process_list()

        # Display processes
        st.subheader("Running Processes")
        st.dataframe(processes_df)

        # Kill process section
        st.subheader("Terminate Process")
        pid_to_kill = st.number_input("Enter PID to terminate", min_value=0, step=1)
        if st.button("Kill Process"):
            if pid_to_kill > 0:
                result = kill_process(pid_to_kill)
                st.write(result)
                st.rerun()  # Refresh the process list
            else:
                st.error("Please enter a valid PID.")

        # Restart process section
        st.subheader("Restart Process")
        pid_to_restart = st.number_input("Enter PID to restart", min_value=0, step=1, key="restart_pid")
        if st.button("Restart Process"):
            if pid_to_restart > 0:
                result = restart_process(pid_to_restart)
                st.write(result)
                st.rerun()
            else:
                st.error("Please enter a valid PID.")

        # Auto optimize
        st.subheader("System Optimization")
        if st.button("Auto Optimize"):
            result = auto_optimize()
            st.write(result)

    with tab4:
        st.header("System Alerts")
        st.write("Alerts will be shown here when usage exceeds 90%.")

        # Check for alerts
        if st.session_state.cpu_data:
            latest_cpu = st.session_state.cpu_data[-1]['cpu']
            latest_memory = st.session_state.memory_data[-1]['memory'] if st.session_state.memory_data else 0.0
            latest_disk = st.session_state.disk_data[-1]['disk'] if st.session_state.disk_data else 0.0

            alerts = []
            if latest_cpu > 90:
                alerts.append(f"CPU usage is {latest_cpu:.1f}% - High usage!")
            if latest_memory > 90:
                alerts.append(f"Memory usage is {latest_memory:.1f}% - High usage!")
            if latest_disk > 90:
                alerts.append(f"Disk usage is {latest_disk:.1f}% - High usage!")

            if alerts:
                for alert in alerts:
                    st.error(alert)
                    # Send notification
                    notification.notify(
                        title="SchedLogic Alert",
                        message=alert,
                        timeout=10
                    )
            else:
                st.success("All system metrics are within normal limits.")

elif page == "Usage Prediction":
    st.title("Usage Prediction Dashboard")

    # Tabs for Usage Prediction
    tab3 = st.tabs(["Predictions"])[0]

    with tab3:
        st.header("Usage Predictions")

        # Get predictions
        predictions = predict_future_usage(hours_ahead=4)
        pred_df = pd.DataFrame(predictions)

        # Display predictions
        st.subheader("Predicted Usage (Next 4 Hours)")
        st.dataframe(pred_df)

        # Prediction charts
        fig_pred = go.Figure()
        fig_pred.add_trace(go.Scatter(x=pred_df['timestamp'], y=pred_df['cpu_pred'], mode='lines+markers', name='CPU Prediction'))
        fig_pred.add_trace(go.Scatter(x=pred_df['timestamp'], y=pred_df['memory_pred'], mode='lines+markers', name='Memory Prediction'))
        fig_pred.add_trace(go.Scatter(x=pred_df['timestamp'], y=pred_df['disk_pred'], mode='lines+markers', name='Disk Prediction'))
        fig_pred.update_layout(title="Usage Predictions", xaxis_title="Time", yaxis_title="Usage %")
        st.plotly_chart(fig_pred)
