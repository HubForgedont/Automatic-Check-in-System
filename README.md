# 🤖 Automatic Check-in System

A flexible and customizable system for automating daily check-ins across various platforms, including websites and mobile applications.

## ✨ Features

- 📅 Schedule automatic check-ins on a daily, weekday, or interval basis
- 🌐 Support for web-based check-ins using Selenium
- 📱 Support for Android app check-ins using ADB
- 🎲 Random timing within specified time ranges to appear more human-like
- 🔄 Configurable retry logic for handling failures
- 📊 Detailed logging of all operations
- 🧩 Easy to extend for additional platform types

## 🚀 Installation

1. Clone this repository:
   ```
   git clone https://github.com/yourusername/automatic-checkin.git
   cd automatic-checkin
   ```

2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

3. For Android app check-ins, ensure ADB is installed and in your PATH.

## ⚙️ Configuration

Create a configuration file by running:
```
python main.py --create-config
```

This will create a default `config.json` file in the `config` directory. Edit this file to configure your check-in platforms.

### 📝 Configuration Example

```json
{
  "max_retries": 3,
  "retry_delay": 5,
  "platforms": {
    "example_web": {
      "type": "web",
      "url": "https://example.com/checkin",
      "schedule_type": "daily",
      "time_range": {
        "start": "09:00",
        "end": "10:00"
      },
      "credentials": {
        "username": "your_username",
        "password": "your_password"
      },
      "selectors": {
        "login": {
          "username_field": "#username",
          "password_field": "#password",
          "submit_button": "#login-button"
        },
        "checkin_button": "#checkin-button",
        "success_indicator": ".success-message"
      },
      "options": {
        "headless": true
      }
    }
  }
}
```

## 🔧 Usage

### Run a one-time check-in

For all configured platforms:
```
python main.py --run-once
```

For a specific platform:
```
python main.py --run-once --platform example_web
```

### Run the scheduler

Start the scheduler to run check-ins according to the configured schedules:
```
python main.py --scheduler
```

### Using a custom configuration file

```
python main.py --scheduler --config /path/to/your/config.json
```

## 🧰 Platform Types

### 🌐 Web Platforms

Web platforms use Selenium to automate browser interactions. Required configuration:

- `url`: The website URL
- `selectors`: CSS selectors for login fields and check-in buttons
- `credentials`: Username and password

### 📱 App Platforms

App platforms use ADB to automate Android app interactions. Required configuration:

- `package_name`: Android package name
- `activity_name`: Main activity name (optional)
- `tap_coordinates`: List of screen coordinates to tap
- `swipe_actions`: List of swipe actions to perform

## ⏰ Schedule Types

- `daily`: Run once per day within a specified time range
- `weekday`: Run on specific days of the week at a specified time
- `interval`: Run at regular intervals (e.g., every 24 hours)

## 🔍 Examples

### 💼 Work Attendance System
```json
{
  "work_attendance": {
    "type": "web",
    "url": "https://company-portal.example.com/attendance",
    "schedule_type": "weekday",
    "days": ["monday", "tuesday", "wednesday", "thursday", "friday"],
    "time": "08:45",
    "credentials": {
      "username": "employee_id",
      "password": "employee_password"
    },
    "selectors": {
      "login": {
        "username_field": "#employeeId",
        "password_field": "#password",
        "submit_button": ".login-btn"
      },
      "checkin_button": ".clock-in-btn",
      "success_indicator": ".success-toast"
    }
  }
}
```

### 🎮 Game Daily Rewards
```json
{
  "game_rewards": {
    "type": "app",
    "package_name": "com.example.game",
    "schedule_type": "daily",
    "time_range": {
      "start": "18:00",
      "end": "22:00"
    },
    "tap_coordinates": [
      {"x": 500, "y": 800, "delay": 2},
      {"x": 300, "y": 1000, "delay": 1}
    ]
  }
}
```

## 🛠️ Extending

To add support for a new platform type:

1. Create a new class that extends `BasePlatform` in the `src/platforms` directory
2. Implement the `check_in()` and `verify_status()` methods
3. Update the `_initialize_platforms()` method in `CheckInManager` to handle your new platform type

## 📋 Troubleshooting

- **Selenium issues**: Make sure you have the appropriate webdriver installed for your browser
- **ADB connection problems**: Check device connection with `adb devices` command
- **Scheduling issues**: Verify system time is correct and check logs for detailed error messages

## 📈 Future Improvements

- [ ] Add support for iOS devices
- [ ] Implement GUI for easier configuration
- [ ] Add email notifications for failed check-ins
- [ ] Support for CAPTCHA solving services

## 📜 License

MIT

## 🙏 Acknowledgements

- Selenium team for the excellent web automation framework
- Schedule library for the simple scheduling capabilities

---

💡 **Pro Tip**: Use environment variables or a secure vault for storing credentials rather than plain text in the config file for production use.
