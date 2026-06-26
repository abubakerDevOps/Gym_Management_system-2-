

import database
from gui.login_window import LoginWindow
from gui.dashboard import Dashboard


def open_dashboard():
    app = Dashboard()
    app.mainloop()


def main():
    database.init_db()
    login = LoginWindow(on_success=open_dashboard)
    login.mainloop()


if __name__ == "__main__":
    main()
