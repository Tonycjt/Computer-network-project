import socket

HOST = "127.0.0.1"

EAST_PORT = 8001
WEST_PORT = 8002


#sends request to an edge server
def request_file(edge_port, filename):
    try:

        #connect to edge server
        with socket.create_connection((HOST, edge_port), timeout=3) as client:

            #send a get request
            client.sendall( f"GET {filename}\n".encode("utf-8"))

            #read response
            with client.makefile("rb") as reader:
                response = reader.readline().decode("utf-8").strip()

            #splits response into status and content
            parts = response.split(" ", 1)

            status = parts[0]

            if len(parts) == 2:
                content = parts[1]
            else:
                content = ""

            return status, content

    #connection error
    except OSError as error:
        return "ERR", f"Connection failed on port {edge_port}: {error}"


def main():

    filename = "segment1.txt" #file name requested (changes based on file name)

    #list of reqquests in order
    requests = [
        ("East", EAST_PORT),
        ("East", EAST_PORT),
        ("West", WEST_PORT)
    ]

    #do each request
    for number, (region, port) in enumerate(requests, start=1):

        print(f"\nRequest {number} - {region}")

        #request file from edge server
        status, content = request_file(port, filename)

        print(f"Status: {status}")
        print(f"Content: {content}")

    print("\nAll requests completed.")


if __name__ == "__main__":
    main()
