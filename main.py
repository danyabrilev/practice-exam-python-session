from database.database_manager import DatabaseManager
from controllers.user_controller import UserController
from controllers.project_controller import ProjectController
from controllers.task_controller import TaskController
from views.main_window import MainWindow


def main() -> None:
	dm = DatabaseManager()
	uc = UserController(dm)
	pc = ProjectController(dm)
	tc = TaskController(dm)
	# breakpoint()
	app = MainWindow(uc, pc, tc)
	app.run()
	dm.close()

if __name__ == "__main__":
	main()