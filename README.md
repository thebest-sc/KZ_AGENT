# KZ_AGENT 🤖

**A Local AI Desktop Agent for Windows**

KZ_AGENT is an experimental AI-powered desktop agent designed to understand user instructions, create task plans, and interact with the Windows desktop.

It uses local AI through Ollama and provides a task-based execution system with plan approval and progress tracking.

> **Status:** Experimental — Under Development

## ✨ Features

- 🧠 Local AI integration with Ollama
- 📋 Automatic task planning
- ✅ Plan approval before execution
- 🖥️ Desktop interaction
- 🖱️ Mouse and keyboard control
- 👁️ Screen capture and visual analysis
- 📁 File and folder operations
- 💾 Task progress and state management
- ⏸️ Pause and resume support
- 🔍 Basic task verification
- 🪟 Tkinter graphical interface

## 🛠️ Technologies

- Python
- Ollama
- Tkinter
- PyAutoGUI
- Pillow
- Requests
- psutil
- pywin32

## 📋 Requirements

- Windows 10 or Windows 11
- Python 3.10 or newer
- Ollama
- A supported local AI model
- Internet connection for downloading dependencies and models

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/thebest-sc/KZ_AGENT.git
```

### 2. Enter the project directory

```bash
cd KZ_AGENT
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Ollama

Download Ollama from:

[https://ollama.com/](https://ollama.com/)

### 5. Download the AI model

```bash
ollama pull qwen2.5:3b
```

### 6. Start KZ_AGENT

```bash
python main.py
```

## 💡 How to Use

1. Start KZ_AGENT.
2. Enter a task in the chat interface.
3. Wait for the AI to generate a plan.
4. Review the proposed actions carefully.
5. Approve the plan to begin execution.
6. Monitor task progress through the interface.

Example task:

```text
Create a folder named KZ_PROJECT on my Desktop.
Create a file named main.py inside it.
Write print('Hello World!') into the file.
```

## 🔐 Safety

KZ_AGENT is experimental software that can interact with your computer.

- Review every generated plan before approving it.
- Do not approve actions you do not understand.
- Back up important files before testing.
- Do not use it with sensitive accounts or confidential information.
- Never share API keys or personal data publicly.

KZ_AGENT is designed with user approval in mind. However, plan approval does not guarantee that every action is safe or correct.

## ⚠️ Limitations

KZ_AGENT is still under development.

- Natural-language task interpretation may be inaccurate.
- Some computer actions may fail.
- Task verification is not perfect.
- Supported actions and applications are limited.
- Performance depends on your computer and local AI model.

Always verify the results of important tasks yourself.

## 🗺️ Roadmap

- [x] Local AI integration
- [x] Task planning
- [x] Approval-based execution
- [x] Desktop interaction
- [x] Task progress tracking
- [x] Pause and resume support
- [x] Improved natural-language understanding
- [x] More supported applications
- [x] Advanced task verification
- [x] Better long-task handling

## 👨‍💻 Developer

Created by **thebest-sc**

GitHub: [https://github.com/thebest-sc](https://github.com/thebest-sc)

## 📄 License

Choose a license for this project before distributing it. See GitHub's license documentation:

[https://choosealicense.com/](https://choosealicense.com/)

---

**KZ_AGENT — Your desktop, powered by local AI.** 🚀
