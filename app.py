
import streamlit as st
import subprocess
import json

st.set_page_config(page_title="Hardware Assistant", page_icon="💻")

# Safe, predefined PowerShell inspection commands
TOOLS = {
    "cpu": "Get-CimInstance Win32_Processor | Select-Object -First 1 Name,NumberOfCores,NumberOfLogicalProcessors | ConvertTo-Json",
    "ram": "Get-CimInstance Win32_PhysicalMemory | Select-Object Capacity,Speed | ConvertTo-Json",
    "gpu": "Get-CimInstance Win32_VideoController | Select-Object Name | ConvertTo-Json",
    "disk": "Get-CimInstance Win32_DiskDrive | Select-Object Model,Size,MediaType | ConvertTo-Json"
}

def inspect_hardware(tool):
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", TOOLS[tool]],
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode != 0 or not result.stdout.strip():
            return None

        return json.loads(result.stdout)

    except Exception:
        return None


def answer_question(question):
    q = question.lower()

    if any(word in q for word in ["ram", "memory"]):
        data = inspect_hardware("ram")
        if not data:
            return "Sorry, RAM information is unavailable."

        if isinstance(data, dict):
            data = [data]

        total = sum(item["Capacity"] for item in data) / (1024 ** 3)
        return f"Your laptop has {total:.2f} GB RAM."

    elif any(word in q for word in ["cpu", "processor", "core"]):
        data = inspect_hardware("cpu")
        if not data:
            return "CPU information is unavailable."

        return (
            f"Processor: {data['Name']}\n"
            f"Cores: {data['NumberOfCores']}\n"
            f"Threads: {data['NumberOfLogicalProcessors']}"
        )

    elif any(word in q for word in ["gpu", "graphics"]):
        data = inspect_hardware("gpu")
        if not data:
            return "GPU information is unavailable."

        if isinstance(data, dict):
            data = [data]

        return "GPU: " + ", ".join(item["Name"] for item in data)

    elif any(word in q for word in ["disk", "storage", "ssd", "hdd"]):
        data = inspect_hardware("disk")
        if not data:
            return "Storage information is unavailable."

        if isinstance(data, dict):
            data = [data]

        result = []
        for item in data:
            size = item["Size"] or 0
            result.append(
                f"{item['Model']}: {size / (1024**3):.2f} GB"
            )

        return "\n".join(result)

    else:
        return "I don't have enough information to answer that question. Try asking about RAM, CPU, GPU or storage."


# Chat interface
st.title("💻 Hardware Q&A Assistant")
st.write("Ask questions about your laptop hardware!")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

question = st.chat_input("Ask about your laptop...")

if question:
    st.session_state.messages.append(
        {"role": "user", "content": question}
    )

    with st.chat_message("user"):
        st.write(question)

    response = answer_question(question)

    st.session_state.messages.append(
        {"role": "assistant", "content": response}
    )

    with st.chat_message("assistant"):
        st.write(response)
