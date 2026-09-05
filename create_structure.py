from pathlib import Path


folders = {
    #"users": "user",
    #"payments": "payment",
    #"tickets": "ticket",
    #"orders": "order",
    "events": "event",

}

files = [
    "controllers.py",
    "services.py",
    "entity.py",
    "interface.py",
]


def create_project_structure():
    for folder, prefix in folders.items():
        folder_path = Path(folder)
        folder_path.mkdir(parents=True, exist_ok=True)

        for file in files:
            file_path = folder_path / f"{prefix}_{file}"
            file_path.touch(exist_ok=True)

        # Create __init__.py
        (folder_path / "__init__.py").touch(exist_ok=True)

    print("Project structure created successfully!")


if __name__ == "__main__":
    create_project_structure()

