import grpc
import calculator_pb2
import calculator_pb2_grpc


def stream_requests():
    for a, b in [(1, 2), (10, 20), (100, 200)]:
        yield calculator_pb2.AddRequest(a=a, b=b)


def run():
    channel = grpc.insecure_channel('localhost:50051')
    stub = calculator_pb2_grpc.CalculatorStub(channel)
    
    response = stub.Add(calculator_pb2.AddRequest(a=5, b=3))
    print(f"5 + 3 = {response.result}")

    for response in stub.StreamAdd(stream_requests()):
        print(f"Stream result = {response.result}")


if __name__ == '__main__':
    run()
