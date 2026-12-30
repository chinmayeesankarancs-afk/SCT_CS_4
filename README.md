# 💻 TAPTORY
### Monitor • Record • Analyze

**An Educational Keyboard Event Monitoring System built with Python.**

Taptory is a desktop-based keyboard event monitoring application designed to demonstrate how keyboard input events can be captured, recorded, timestamped, and analyzed within a controlled environment.

Built with Python and Tkinter, the application provides an interactive interface for observing keyboard activity in real time while highlighting the importance of responsible monitoring, user awareness, and data privacy.

---

## 🌿 About the Project

Keyboard event monitoring plays an important role in understanding how input devices interact with software applications. Although keylogging technology can have legitimate applications in testing, research, and security awareness, it can also be misused for unauthorized surveillance.

Taptory explores this technology from an educational and ethical perspective.

Instead of monitoring system-wide keyboard activity, Taptory captures input exclusively within its dedicated testing area. Users can observe keyboard events, review recorded activity, and examine locally stored session logs.

The project aims to make keyboard event monitoring understandable through a practical, interactive desktop application.

---

## ✨ Features

### ⌨️ Live Keyboard Monitoring
- Capture keyboard events within the application's dedicated input area.
- Display keystrokes in real time.
- Recognize special keys such as Enter, Space, Backspace, Tab, and Escape.
- Display timestamps alongside recorded events.

### 📊 Monitoring Dashboard
- Start and stop keyboard event recording.
- View the current monitoring status.
- Track the total number of recorded events.
- Monitor session duration.
- Access essential controls through a centralized dashboard.

### 📝 Log Management
- Maintain a record of captured keyboard events.
- Save session data locally in a text file.
- Clear recorded logs when required.
- Export recorded information for later inspection.
- Open saved log files directly from the application.

### ⚙️ Application Settings
- Dedicated settings interface.
- Application configuration and monitoring preferences.

### 📖 About Section
- Overview of Taptory.
- Information about its purpose and functionality.
- Emphasis on ethical keyboard monitoring practices.

---

## 🖥️ Interface Overview

Taptory features a retro-inspired terminal interface with a distinctive phosphor-green visual identity.

The design takes inspiration from classic computer terminals, combining:

- Dark backgrounds with green accents.
- Terminal-inspired typography.
- Minimal, structured interface elements.
- Dashboard-based navigation.
- Clear monitoring status indicators.

The interface is designed to provide a focused monitoring experience while maintaining readability and usability.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Tkinter | Desktop graphical user interface |
| Python File Handling | Local log creation and storage |
| Tkinter Event Bindings | Keyboard event detection |
| Python Standard Libraries | Application functionality and utilities |

---

## 📂 Project Structure

```text
Taptory/
│
├── pages/
│   ├── __init__.py
│   ├── about.py
│   ├── dashboard.py
│   ├── logs_page.py
│   └── settings_page.py
│
├── tests/
│   └── test_taptory.py
│
├── app.py
├── icons.py
├── logger_engine.py
├── main.py
├── theme.py
├── widgets.py
├── README.md
└── .gitignore
```

### Core Components

- **main.py** – Application entry point.
- **app.py** – Main application structure and navigation.
- **logger_engine.py** – Keyboard event monitoring and logging functionality.
- **widgets.py** – Reusable interface components.
- **theme.py** – Application styling and visual configuration.
- **icons.py** – Interface icon definitions.
- **pages/** – Individual application pages.
- **tests/** – Project testing components.

---

## 🚀 Getting Started

### Prerequisites

- Python 3.x
- Tkinter (usually included with standard Python installations)
- A compatible desktop environment.

### Installation

**1. Clone the repository**

```bash
git clone <your-repository-url>
```

**2. Navigate to the Taptory directory**

```bash
cd Skillcraft-Projects/Taptory
```

**3. Run the application**

```bash
python main.py
```

The Taptory desktop application should now launch.

---

## 📌 How to Use

1. Launch Taptory using the application entry point.
2. Navigate to the Dashboard.
3. Start a monitoring session.
4. Enter text within the designated testing input area.
5. Observe keyboard events appearing in the live monitoring panel.
6. Review event counts and session duration.
7. Stop monitoring when finished.
8. Access the Logs section to review recorded activity.
9. Export or open the locally saved log file when needed.

---

## 🔐 Ethical Considerations & Privacy

Taptory is developed strictly as an educational and controlled keyboard event monitoring project.

Its monitoring functionality is intentionally restricted to the application's dedicated testing input area.

**Privacy and safety boundaries:**

- No system-wide keyboard monitoring.
- No hidden or background surveillance.
- No unauthorized password or credential collection.
- No clipboard monitoring or screenshot capture.
- No remote transmission of recorded keystrokes.
- No automatic startup or covert execution.

Recorded information is intended for local testing and demonstration purposes.

Users should always understand when monitoring is active and ensure that keyboard monitoring is performed only with appropriate awareness and authorization.

---

## 🎯 Project Objectives

- Understand keyboard event handling in Python.
- Explore the fundamentals of input monitoring and event logging.
- Implement real-time event capture within a controlled application.
- Work with timestamps and local file management.
- Develop a functional desktop application using Tkinter.
- Promote awareness of ethical monitoring and responsible data handling.

---

## 🔮 Future Scope

Potential areas for further development include:

- Enhanced log filtering and categorization.
- Improved session analysis and reporting.
- Additional keyboard event visualizations.
- Expanded application configuration options.
- Enhanced accessibility and interface customization.

---

## 👩‍💻 Developed As

**SkillCraft Technology – Project 4**

An educational implementation exploring keyboard event monitoring, application development, and responsible security practices.

---

### 💚 TAPTORY
**Monitor • Record • Analyze**

*Understand the keystrokes. Respect the privacy.*

## Copyright & Usage Disclaimer

© 2026 Chinmayee Sankaran. All Rights Reserved.

This project, **Taptory**, was developed as part of the SkillCraft internship program.

The source code and associated materials are provided for educational and demonstration purposes only.

- You may view the repository for learning and reference.
- Copying, redistributing, modifying, or using this project, in whole or in part, for commercial or personal purposes without prior written permission from the author is not permitted.
- Proper credit must be given to the original author if permission is granted for any form of reuse.

Unauthorized reproduction or distribution of this project or its contents is prohibited.