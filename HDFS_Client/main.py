import sys
from file_browser import FileBrowser

def main():
    HDFS_HOST = "localhost"
    HDFS_PORT = 9870
    HDFS_USER = "root"
    print("=" * 50)
    print("HDFS File Browser")
    print("=" * 50)
    print("Host: " + str(HDFS_HOST))
    print("Port: " + str(HDFS_PORT))
    print("User: " + str(HDFS_USER))
    print("=" * 50)
    print()
    try:
        browser = FileBrowser(host=HDFS_HOST, port=HDFS_PORT, user=HDFS_USER)
        browser.run()
    except KeyboardInterrupt:
        print("\nApplication closed by user")
        sys.exit(0)
    except Exception as error:
        print("\nError starting application: " + str(error))
        sys.exit(1)

if __name__ == "__main__":
    main()
