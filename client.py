import os
import requests

SERVER = "http://127.0.0.1:5000"


def upload_file(filepath):
    if not os.path.exists(filepath):
        print("File does not exist.")
        return
    with open(filepath, "rb") as f:
        files = {
            "file": (os.path.basename(filepath), f)
        }
        response = requests.post(
            SERVER + "/upload",
            files=files
        )
    try:
        print(response.json())
    except:
        print(response.text)

def download_file(filename):

    filename = filename.strip()

    response = requests.get(
        f"{SERVER}/download/{filename}"
    )

    if response.status_code == 200:

        output_file = "downloaded_" + filename

        with open(output_file, "wb") as f:
            f.write(response.content)

        print(f"\nDownload Successful!")
        print(f"Saved as: {output_file}")

    else:
        try:
            print(response.json())
        except:
            print(response.text)


while True:

    print("\n1. Upload")
    print("2. Download")
    print("3. Exit")
    choice = input("Enter choice: ").strip()

    if choice == "1":
        path = input("File path: ").strip()
        upload_file(path)
    elif choice == "2":
        filename = input("Filename: ").strip()
        download_file(filename)
    elif choice == "3":
        print("Goodbye!")
        break
    else:
        print("Invalid choice.")