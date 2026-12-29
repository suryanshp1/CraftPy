def main():
    # You can use print statements for debugging — they show up in the tester output.
    print("Logs from your program will appear here!")

    # Stage 1: create a UDP server socket bound to 127.0.0.1:2053 and reply to queries.
    # Uncomment the code below, run `python tester.py` and read the stage instructions.
    #
    # import socket
    # udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    # udp_socket.bind(("127.0.0.1", 2053))
    # while True:
    #     data, source = udp_socket.recvfrom(512)
    #     udp_socket.sendto(b"", source)


if __name__ == "__main__":
    main()
