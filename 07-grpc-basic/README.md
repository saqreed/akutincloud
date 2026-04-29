# Практика 07: gRPC Basic

Практика реализует gRPC-калькулятор с unary RPC `Add` и bidirectional streaming RPC `StreamAdd`.

## Подготовка

```bash
python -m pip install -r requirements.txt
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. calculator.proto
```

Команда генерации создаст `calculator_pb2.py` и `calculator_pb2_grpc.py`.

## Запуск

В первом терминале:

```bash
python server.py
```

Во втором терминале:

```bash
python client.py
```
