import sys
from gui.file_browser import FileBrowser

def main():
    HDFS_HOST = "localhost"
    HDFS_PORT = 9870
    HDFS_USER = "root"
    print("=" * 50)
    print("HDFS File Browser")
    print("=" * 50)
    print(f"Host: {HDFS_HOST}")
    print(f"Port: {HDFS_PORT}")
    print(f"User: {HDFS_USER}")
    print("=" * 50)
    print()
    try:
        browser = FileBrowser(host=HDFS_HOST, port=HDFS_PORT, user=HDFS_USER)
        browser.run()
    except KeyboardInterrupt:
        print("\nApplication closed by user")
        sys.exit(0)
    except Exception as error:
        print(f"\nError starting application: {error}")
        sys.exit(1)

if __name__ == "__main__":
    main()
