from contextlib import contextmanager


@contextmanager
def connect(url):
    print("连接到: ", url)
    yield f"返回连接对象: {url}"
    print("断开连接: ", url)



with connect("192.168.1.1") as conn:
    print(f"接收到: {conn}后执行逻辑")