"""
smart_fallback.py - Intelligent rule-based IT support responses
Used when the Groq API is unavailable or the key is expired.
"""

import re
import random

# ─── Rich IT Knowledge Base ───────────────────────────────────────────────────
KNOWLEDGE_BASE = [
    {
        "patterns": [r"print", r"printer", r"offline", r"not print"],
        "responses": [
            """**Printer showing offline? Here's how to fix it:**

1. **Check physical connections** – ensure USB/network cable is firmly connected, or that the printer is on the same Wi-Fi as your PC.
2. **Restart the printer** – turn it off, wait 30 seconds, turn it back on.
3. **Set as default printer** – Go to *Settings → Bluetooth & devices → Printers & scanners*, right-click your printer → **Set as default**.
4. **Remove and re-add the printer** – click **Remove device**, then **Add a device**.
5. **Clear print queue** – Open Services (`Win+R` → `services.msc`), find **Print Spooler**, right-click → **Restart**.
6. **Update printer driver** – visit the manufacturer's website or use Windows Update.

Still stuck? Call IT support at **Ext. 9999**."""
        ]
    },
    {
        "patterns": [r"password", r"forgot.*pass", r"reset.*pass", r"can't log", r"cannot log", r"locked out"],
        "responses": [
            """**Password Reset / Account Locked:**

1. **Self-service portal** – Visit `https://portal.company.com/reset-password` and click **Forgot Password**.
2. **Enter your Employee ID** and check your registered email/phone for a verification code.
3. **Create a new password** – must be 8+ characters with at least one uppercase letter, number, and special character.
4. **Account locked?** – After 5 failed attempts, accounts lock for 15 minutes. Wait or contact IT.
5. **Emergency reset** – Call IT helpdesk at **Ext. 9999** with your Employee ID ready.

> Tip: Use a passphrase like `Coffee@Monday2025!` – easy to remember, hard to crack."""
        ]
    },
    {
        "patterns": [r"slow", r"lag", r"freeze", r"hang", r"performance", r"speed up"],
        "responses": [
            """**Computer Running Slow – Quick Fixes:**

1. **Restart your PC** – fixes ~60% of slowdown issues.
2. **Check Task Manager** (`Ctrl+Shift+Esc`) → **CPU/Memory** tab. Kill any process using >80% resources.
3. **Free up disk space** – Run Disk Cleanup: `Win+R` → `cleanmgr` → check all boxes → OK.
4. **Disable startup programs** – Task Manager → **Startup** tab → disable unnecessary apps.
5. **Run a malware scan** – Open **Windows Security** → **Quick Scan**.
6. **Check for Windows Update** – outdated drivers can cause slowdowns.
7. **Upgrade RAM?** – If consistently at 90%+ memory, contact IT for a hardware upgrade request.

If the issue persists, raise a hardware ticket at the **IT Service Portal**."""
        ]
    },
    {
        "patterns": [r"email", r"outlook", r"mail", r"inbox", r"send.*mail", r"receive.*mail"],
        "responses": [
            """**Email / Outlook Issues:**

**Can't send or receive emails:**
1. Check your internet/VPN connection first.
2. Restart Outlook – hold `Ctrl` while clicking Outlook icon → choose *Safe Mode*.
3. Check mailbox size – you may be over quota. Delete/archive old emails.
4. Repair Outlook: *File → Account Settings → Repair*.

**Outlook not opening:**
- Run: `Win+R` → `outlook.exe /safe`

**Emails going to Junk:**
- Right-click the email → **Mark as not junk** → **Never block sender**

**Out of office not working:**
- File → Automatic Replies → ensure it's turned on with correct dates.

Contact IT at **Ext. 9999** if the issue continues."""
        ]
    },
    {
        "patterns": [r"vpn", r"remote", r"connect.*work", r"work.*home", r"remote access"],
        "responses": [
            """**VPN Connection Issues:**

1. **Check internet** – make sure you have a working internet connection first.
2. **Restart VPN client** – fully close and reopen the VPN application.
3. **Reconnect:**
   - Open **Cisco AnyConnect** (or your VPN client)
   - Enter: `vpn.company.com`
   - Use your **Employee ID + password**
4. **Firewall blocking VPN?**
   - Windows Security → Firewall → Allow VPN app through firewall
5. **Reinstall VPN client** – download from the IT portal.
6. **Multi-factor authentication** – ensure your MFA app (Microsoft Authenticator) is up to date.

For VPN credentials reset, call IT: **Ext. 9999**."""
        ]
    },
    {
        "patterns": [r"wifi", r"internet", r"network", r"no.*connection", r"connection.*drop", r"disconn"],
        "responses": [
            """**No Internet / Network Connection:**

1. **Check the basics** – Is Wi-Fi enabled? Is the Ethernet cable plugged in?
2. **Restart your router/switch** – unplug, wait 30 sec, plug back in.
3. **Forget & reconnect Wi-Fi:**
   - Settings → Network → Wi-Fi → click your network → **Forget** → reconnect.
4. **Flush DNS cache:**
   - Open Command Prompt as Admin → type: `ipconfig /flushdns`
5. **Reset network stack:**
   - CMD (Admin): `netsh int ip reset` then `netsh winsock reset` then restart.
6. **Check network status** – visit the IT Network Status page on the intranet.

Still no connection? Contact IT: **Ext. 9999**."""
        ]
    },
    {
        "patterns": [r"2fa", r"two.factor", r"authenticat", r"mfa", r"microsoft authenticator", r"otp", r"one.time"],
        "responses": [
            """**Setting Up Two-Factor Authentication (2FA/MFA):**

1. **Install the app** – Download **Microsoft Authenticator** from App Store / Google Play.
2. **Register your account:**
   - Go to `https://aka.ms/mfasetup`
   - Sign in with your company email
   - Click **Add sign-in method** → choose **Authenticator app**
3. **Scan the QR code** shown on screen with the Authenticator app.
4. **Test it** – Sign out and sign back in. You'll get a push notification to approve.

**Backup options:**
- Backup phone number (SMS code)
- Use a hardware security key (request from IT)

Lost your phone? Call IT immediately: **Ext. 9999** to temporarily bypass MFA."""
        ]
    },
    {
        "patterns": [r"software", r"install", r"application", r"app.*not.*work", r"program"],
        "responses": [
            """**Software Installation / Application Issues:**

**Need new software installed:**
1. Check the **IT Self-Service Portal** – many apps are available for self-install.
2. Submit a **Software Request ticket** with business justification.
3. Standard approval time: 1-2 business days.

**Application not working:**
1. Restart the application.
2. Run as Administrator – right-click the app → **Run as administrator**.
3. Clear app cache/temp files: `Win+R` → `%temp%` → delete all files.
4. Repair/reinstall – Control Panel → Programs → select app → **Repair**.
5. Check for updates within the app.

Contact IT at **Ext. 9999** for licensed software requests."""
        ]
    },
    {
        "patterns": [r"blue.*screen", r"bsod", r"crash", r"restart.*itself", r"shut.*down"],
        "responses": [
            """**Blue Screen of Death (BSOD) / System Crash:**

1. **Note the error code** – e.g., `MEMORY_MANAGEMENT`, `DRIVER_IRQL_NOT_LESS_OR_EQUAL`
2. **Restart your PC** – a one-time BSOD is usually harmless.
3. **Check Windows Event Viewer:**
   - `Win+X` → Event Viewer → Windows Logs → System → look for red **Critical** errors.
4. **Update drivers** – especially GPU and chipset drivers.
5. **Run memory test:** `Win+R` → `mdsched.exe` → restart to check RAM.
6. **Check disk health:** CMD → `chkdsk /f /r C:` → restart.
7. **Scan for malware** – Windows Security → Full scan.

If BSODs are frequent, **contact IT immediately** – your hardware may be failing.
📞 **Ext. 9999**"""
        ]
    },
    {
        "patterns": [r"virus", r"malware", r"hack", r"suspicious", r"phish", r"spam"],
        "responses": [
            """**Virus / Malware / Security Threat:**

**If you suspect malware:**
1. **Disconnect from the network immediately** (unplug Ethernet or disable Wi-Fi).
2. **Do NOT shut down** – this can destroy forensic evidence.
3. **Call IT Security NOW: Ext. 9999** – this is a Priority 1 incident.

**Phishing email received?**
- Do NOT click any links or download attachments.
- Forward the email to `security@company.com`.
- Report it using the **Phish Alert Button** in Outlook.

**Preventive measures:**
- Never share your password, even with IT staff.
- Always verify unexpected requests via phone.
- Keep your OS and antivirus updated.

🚨 **Security incidents should always be reported immediately.**"""
        ]
    },
    {
        "patterns": [r"hello", r"hi\b", r"hey", r"good morning", r"good afternoon", r"howdy", r"greet"],
        "responses": [
            "Hello! 👋 I'm your IT Support Assistant. How can I help you today? You can ask me about passwords, printers, email, VPN, software, or any other IT issue.",
            "Hi there! Welcome to TechSupport AI. What IT issue can I help you solve today?",
            "Hey! Good to see you. I'm here to help with any technical issues. What's going on?"
        ]
    },
    {
        "patterns": [r"joke", r"funny", r"laugh", r"humor", r"cheer"],
        "responses": [
            "😄 **Tech Joke Time!**\n\nWhy do programmers prefer dark mode?\n\n*Because light attracts bugs!* 🐛",
            "😄 **Here's one:**\n\nA SQL query walks into a bar, walks up to two tables and asks...\n\n*'Can I join you?'* 🍺",
            "😄 **Classic IT humor:**\n\nHow many programmers does it take to change a light bulb?\n\n*None. That's a hardware problem!* 💡",
            "😄 **For you:**\n\nWhy was the computer cold?\n\n*It left its Windows open!* 🪟"
        ]
    },
    {
        "patterns": [r"stress", r"tired", r"overwhelm", r"anxious", r"burn.?out", r"exhaust", r"relax", r"breath"],
        "responses": [
            """**Take a Break – You've Got This! 💪**

Here's a quick **2-minute reset:**

1. **Box Breathing:** Inhale 4 sec → Hold 4 sec → Exhale 4 sec → Hold 4 sec. Repeat 4 times.
2. **Stretch:** Roll your shoulders back, stretch your neck side to side.
3. **Eye Rest:** Look at something 20 feet away for 20 seconds (20-20-20 rule).
4. **Hydrate:** Go grab a glass of water. Seriously. 💧

> *"A computer once beat me at chess, but it was no match for me at kickboxing."*

Remember – IT issues are temporary. Take it one ticket at a time! 😊"""
        ]
    },
    {
        "patterns": [r"thank", r"thanks", r"thx", r"appreciate"],
        "responses": [
            "You're welcome! 😊 If you have any other IT issues, feel free to ask anytime.",
            "Glad I could help! Don't hesitate to reach out if anything else comes up.",
            "Happy to assist! Remember, IT support is always here for you. Have a great day! 🎉"
        ]
    },
    {
        "patterns": [r"bye", r"goodbye", r"see you", r"logout", r"exit"],
        "responses": [
            "Goodbye! 👋 Stay tech-savvy and have a wonderful day!",
            "See you later! Remember, IT support is just a message away. Take care! 😊"
        ]
    },
]

FALLBACK_RESPONSES = [
    """I understand you're facing an issue. Could you provide more details so I can help better?

Common IT topics I can help with:
- 🔐 **Password resets** and account issues
- 🖨️ **Printer** problems
- 📧 **Email** and Outlook issues
- 🌐 **VPN** and network connectivity
- 💻 **Software** installation and crashes
- 🔒 **2FA/MFA** setup
- 🦠 **Virus/Malware** concerns

Or call IT directly: **Ext. 9999**""",

    """I'm not sure I fully understood that. Could you rephrase or be more specific?

For urgent issues, contact IT support at **Ext. 9999** or email **helpdesk@company.com**."""
]


def get_smart_response(user_message: str) -> str:
    """Match user message to best IT response using keyword patterns."""
    text = user_message.lower().strip()

    for entry in KNOWLEDGE_BASE:
        for pattern in entry["patterns"]:
            if re.search(pattern, text, re.IGNORECASE):
                return random.choice(entry["responses"])

    return random.choice(FALLBACK_RESPONSES)
