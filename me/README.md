# Me - Personal Space
#### Video Demo: <https://youtu.be/f1E3n_2SArg>
#### Description:

`Me` is a web-based personal productivity and emotional tracking application built using Python, Flask, SQL (SQLite), HTML, CSS, and JavaScript. The application serves as a unified private dashboard for users to manage their daily tasks, track their mood patterns over time, and keep a timestamped digital diary or notebook.

---

## Features Implemented

1. **Dynamic To-Do List with Success Feedback:** Users can add daily tasks and toggle their completion status. When a task is completed, it visually updates with a striethrough and changes its border color to green. Once all tasks for the day are finished, a success banner dynamically appears to motivate the user.

2. **Personal Timestamped Notebook:** A secure digital diary where users can write down their thoughts. Notes are saved automatically with the user's local client-side date and time using JavaScript injection into hidden forms, ensuring accurate time logs regardless of server location. Users also have the ability to delete single notes or wipe the notebook completely.

3. **Weekly Mood Tracker:** Located in the global navigation bar, users can select an emoji that represents their current feeling. The application stores this data and fetches a calculated weekly percentage showing how often they felt that specific mood, offering a simple mental health insight.

---

## Files Structure and Content

### 1. `app.py`
This is the main controller of the application containing all Flask routes and backend logic:
* Handles user authentication (`/login`, `/register`, `/logout`) utilizing `generate_password_hash` and `check_password_hash` for secure credential management.
* Manages the SQL database queries for inserting, toggling, and deleting tasks and notes dynamically bound to the current logged-in user session (`session["user_id"]`).
* Automates database schema validation on startup (ensuring columns like `is_done` exist in the database seamlessly).

### 2. `templates/` (UI Views)
* `layout.html`: The base boilerplate configuration that maintains a uniform web layout. It embeds the CSS styles and houses the central `mood-emojis` navbar alongside the user state checking script.
* `index.html`: The core dashboard rendering the interactive To-Do application, structural loops for listing tasks, and condition checks for displaying the completion celebration banner.
* `notebook.html`: Contains the interface for creating and reviewing notes. Includes the JavaScript function `setClientDateTime()` to pass accurate time objects to the backend securely.
* `login.html` & `register.html`: Clean interfaces ensuring robust validation parameters on user onboarding forms.

### 3. `static/style.css`
A custom CSS sheet maintaining a high-fidelity, polished purple pastel theme (`#6200ee`). It standardizes grid margins, input text parameters, buttons, component states, and handles responsiveness across standard browser frame resolutions.

### 4. `me.db`
An SQLite relational database tracking 3 main tables structured logically via foreign keys pointing back to the `users` primary identifiers to protect private user scope data.
