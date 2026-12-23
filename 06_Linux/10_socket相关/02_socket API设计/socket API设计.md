# socket API设计

[TOC]

## socket API历史

在`1980`年代初，`TCP/IP`协议移植`BSD Uinx`的过程中，出现原有的用户态接口不能满足这套协议栈的要求，于是伯克利大学设计了最早的`socket API`，并和`TCP/IP`协议栈随着`BSD 4.2`版本一同发布 

### 提出与发明

- **背景**：`1980` 年代初 `DARPA` 决定用 `TCP/IP` 取代 `ARPANET` 旧 `NCP` 协议（`1983` 年 `1` 月 `1` 日全网切换），并出资将 `TCP/IP` 移植进 `BSD Unix`
- **最早的实现**：`BBN` 公司的 `Rob Gurwitz` 为 `4.1aBSD` 编写了第一份 `TCP/IP` 协议栈，网络通过 `/dev/tcp` 式设备文件访问——打开路径即建连接，没有独立的网络 `API`，寻址与连接语义只能塞进 `open`/`ioctl`
- **socket 方案**：`UC Berkeley` 的 `CSRG`（以 `Bill Joy` 为核心）设计了 `socket` 接口作为替代：保留"网络端点是文件描述符，可复用 `read`/`write`/`close`"的契约，另为文件所没有的寻址、监听、连接语义新增 `socket`/`bind`/`listen`/`accept`/`connect` 等专用调用
- **问世**：`4.2BSD`（`1983` 年 `8` 月）随完整 `TCP/IP` 栈发布 `socket API`，`BBN` 的协议栈也被改写为使用 `socket` 接口
- **竞争路线**：同期 `Dennis Ritchie` 提出 `STREAMS`（`Research Unix` 第 `8` 版，`1985` 年），走可堆叠流模块路线；最终 `BSD socket` 随 `4.2BSD` 的广泛传播胜出，成为事实标准

### 标准化时间线

- **1983 年**：`4.2BSD` 首次引入 `socket API`，确立"网络通信句柄就是文件描述符"的契约，随 `BSD` 传播成为事实标准
- **1990 年代**：`POSIX` 起草 `POSIX.1g`（协议无关网络接口），未单独发布为正式标准，其内容并入后续修订
- **2001 年**：`IEEE 1003.1-2001`（`Single UNIX Specification Issue 6`）将 `socket` 接口正式收编为 `POSIX` 基础标准
- **此后各版**：现行 `IEEE 1003.1-2024` 持续收录，接口形态基本稳定

## POSIX标准的socket接口

`POSIX` 规定的 `socket` 接口集中在 `<sys/socket.h>`（名字解析在 `<netdb.h>`），可分为四组：**建立与连接**、**数据收发**、**控制与查询**、**名字解析**。此外 `POSIX` 还规定通用 `I/O` 接口对 `socket` 描述符同样有效，即 `read`/`write`/`close`/`select`/`poll`/`fcntl` 可直接操作 `socket`

### 建立与连接

| 接口原型                                                     | 主要功能                             |
| :----------------------------------------------------------- | :----------------------------------- |
| `int socket(int domain, int type, int protocol)`             | 创建套接字，返回描述符               |
| `int socketpair(int domain, int type, int protocol, int sv[2])` | 创建一对已互连的套接字（本机通信）   |
| `int bind(int sockfd, const struct sockaddr *addr, socklen_t addrlen)` | 绑定本地地址                         |
| `int listen(int sockfd, int backlog)`                        | 转为被动监听，设置待接入队列长度     |
| `int accept(int sockfd, struct sockaddr *addr, socklen_t *addrlen)` | 取出一个已完成连接，返回新描述符     |
| `int connect(int sockfd, const struct sockaddr *addr, socklen_t addrlen)` | 主动发起连接（或为数据报指定默认对端） |

### 数据收发

| 接口原型                                                     | 主要功能                                   |
| :----------------------------------------------------------- | :----------------------------------------- |
| `ssize_t send(int sockfd, const void *buf, size_t len, int flags)` | 向已连接对端发送数据                       |
| `ssize_t recv(int sockfd, void *buf, size_t len, int flags)` | 从已连接对端接收数据                       |
| `ssize_t sendto(int sockfd, const void *buf, size_t len, int flags, const struct sockaddr *dest_addr, socklen_t addrlen)` | 发送数据并指定目的地址（无连接场景）       |
| `ssize_t recvfrom(int sockfd, void *buf, size_t len, int flags, struct sockaddr *src_addr, socklen_t *addrlen)` | 接收数据并取回源地址                       |
| `ssize_t sendmsg(int sockfd, const struct msghdr *msg, int flags)` | 以消息结构发送：散列缓冲、控制信息、目的地址 |
| `ssize_t recvmsg(int sockfd, struct msghdr *msg, int flags)` | 以消息结构接收：散列缓冲、控制信息、源地址 |

### 控制与查询

| 接口原型                                                     | 主要功能                             |
| :----------------------------------------------------------- | :----------------------------------- |
| `int shutdown(int sockfd, int how)`                          | 关闭连接的读方向、写方向或双向       |
| `int setsockopt(int sockfd, int level, int optname, const void *optval, socklen_t optlen)` | 设置套接字选项                       |
| `int getsockopt(int sockfd, int level, int optname, void *optval, socklen_t *optlen)` | 读取套接字选项                       |
| `int getsockname(int sockfd, struct sockaddr *addr, socklen_t *addrlen)` | 查询本地绑定地址                     |
| `int getpeername(int sockfd, struct sockaddr *addr, socklen_t *addrlen)` | 查询对端地址                         |

### 名字解析

| 接口原型                                                     | 主要功能                                   |
| :----------------------------------------------------------- | :----------------------------------------- |
| `int getaddrinfo(const char *node, const char *service, const struct addrinfo *hints, struct addrinfo **res)` | 主机名/服务名解析为地址列表，协议无关       |
| `void freeaddrinfo(struct addrinfo *res)`                    | 释放 `getaddrinfo` 返回的地址链表           |
| `int getnameinfo(const struct sockaddr *addr, socklen_t addrlen, char *host, socklen_t hostlen, char *serv, socklen_t servlen, int flags)` | 地址反向解析为主机名与服务名               |

## socket兼容层的设计

`Unix`的“一切皆文件”设计哲学下，文件被抽象成了句柄，也有一套对应的`IO`接口`open/close/read/write`,这套`IO`接口在处理网络协议栈时并不能提供很好的抽象，于是需要`socket API`提供一套全新的`IO`+通信端点接口控制接口。同时符合`Uinx`的一切皆文件的设计哲学，可以完美的利用已有的机制，虽然在发展历史的章节中提到了`socket API`最早是和`TCP/IP`协议族一起发布的，但`socket`并不绑定`TCP/IP`协议，而是可以根据`domain`的值支持不同的协议族

**socket的良好的兼容层设计来自这几点**

| 设计决策     | 机制                                                         | 扩展时的效果                                                 |
| ------------ | ------------------------------------------------------------ | ------------------------------------------------------------ |
| 抽象取最小集 | 只约定"通信端点：能收发字节"，不约定 `TCP/IP` 细节           | 蓝牙、`CAN`、`netlink` 都能自称端点                          |
| 向量表分发   | `proto_ops` 一族一张；内核侧 `sock_register`开放注册         | 新族填自己的表即可，通用层一行不改                           |
| 地址不透明   | `sockaddr` 只是信封，格式各族私有，通用层只传指针+长度       | 地址从 `IP+`端口换成路径名、`ifindex`、算法名，接口签名不变  |
| 语义正交拆分 | `type`（流/数据报）与 `domain` 独立；数据面复用 `fd` 生态    | 新族免费获得 `poll/select/epoll/close` 全套                  |
| 抽象层够薄   | 只锁函数签名，不锁每个调用的具体语义；`bind/connect` 等允许各族重新解释（`AF_ALG` 的 `bind=`选算法，`AF_XDP` 的 `sendmsg` 闲置） | 不天然贴合的族也能"硬塞"进来，族数扩到 `46`；代价是同一调用跨族语义模糊，`POSIX` 只标准化 `AF_INET/AF_UNIX` 子集 |

**关于数据传输**

**所有 domain 的 sendmsg/recvmsg 都以 struct msghdr 为统一参数（接口契约无例外）；msghdr 承载的是数据描述而非数据本体；绝大多数族经它收发数据，但 AF_XDP 只把它当门铃，数据面走 mmap 环**

`msghdr` 是个定长小结构（几十字节），不管你发 `1` 字节还是 `1MB`，它都一样大。真正的数据字段是 `msg_iter`（`iov_iter`），`struct iov_iter` 是内核的"统一内存流读取器"——把各种形态的内存抽象成一条带游标的字节流

```c
//linux-7.3\include\linux\socket.h
struct msghdr {
	//...
	struct iov_iter	msg_iter;	/* data */
	//...
};

//linux-7.3\include\linux\uio.h
struct iov_iter {
	//...
	union {
		struct iovec __ubuf_iovec;
		struct {
			union {
                const struct iovec *__iov;      // 用户散列缓冲（sendmsg 走这个）
                const struct kvec *kvec;        // 内核缓冲
                const struct bio_vec *bvec;     // 块层页
                const struct folio_queue *folioq; // pipe（splice）
                struct xarray *xarray;
                void __user *ubuf;              // 单段用户缓冲
            };
		};
	};
	//...
};
```

注意连 `iovec` 数组本身都是内核拷进来的一份小副本（`import_iovec` 干的），但 `iov_base` **仍指向用户态内存**。

## Linux socket套接字类型

### type

`type` 的低 `4` 位是套接字类型，由 `SOCK_TYPE_MASK`（`0xf`）取出：

| 值   | 宏               | 含义                                      |
| :--- | :--------------- | :---------------------------------------- |
| `1`  | `SOCK_STREAM`    | 面向连接的字节流，如 `TCP`                |
| `2`  | `SOCK_DGRAM`     | 无连接数据报，如 `UDP`                    |
| `3`  | `SOCK_RAW`       | 原始报文，由调用者处理协议头              |
| `4`  | `SOCK_RDM`       | 可靠消息投递                              |
| `5`  | `SOCK_SEQPACKET` | 面向连接、保留消息边界                    |
| `6`  | `SOCK_DCCP`      | `Datagram Congestion Control Protocol`    |
| `10` | `SOCK_PACKET`    | 旧的设备层收包接口，已被 `AF_PACKET` 取代 |

低 `4` 位以外是创建标志，可与类型按位或：

| 宏              | 含义                                            |
| :-------------- | :---------------------------------------------- |
| `SOCK_CLOEXEC`  | 创建出的 `fd` 带 `O_CLOEXEC`，`exec` 时自动关闭 |
| `SOCK_NONBLOCK` | 创建出的 `fd` 为非阻塞，等同 `O_NONBLOCK`       |

例如 `SOCK_STREAM | SOCK_CLOEXEC | SOCK_NONBLOCK`

## Linux socket协议族

### domain

`domain` 是地址族（`address domain`），决定地址格式和协议栈。当前 `AF_MAX` 为 `46`，取值如下

| 值   | 宏                        | 含义                                                   |
| :--- | :------------------------ | :----------------------------------------------------- |
| `0`  | `AF_UNSPEC`               | 未指定                                                 |
| `1`  | `AF_UNIX` / `AF_LOCAL`    | 本机 `Unix` 域套接字                                   |
| `2`  | `AF_INET`                 | `IPv4`                                                 |
| `3`  | `AF_AX25`                 | 业余无线电 `AX.25`                                     |
| `4`  | `AF_IPX`                  | `Novell IPX`                                           |
| `5`  | `AF_APPLETALK`            | `AppleTalk`                                            |
| `6`  | `AF_NETROM`               | 业余无线电 `NET/ROM`                                   |
| `7`  | `AF_BRIDGE`               | 网桥                                                   |
| `8`  | `AF_ATMPVC`               | `ATM` 永久虚电路                                       |
| `9`  | `AF_X25`                  | `X.25`                                                 |
| `10` | `AF_INET6`                | `IPv6`                                                 |
| `11` | `AF_ROSE`                 | 业余无线电 `ROSE`                                      |
| `12` | `AF_DECnet`               | `DECnet`                                               |
| `13` | `AF_NETBEUI`              | `NetBEUI`（保留）                                      |
| `14` | `AF_SECURITY`             | 安全回调伪地址族                                       |
| `15` | `AF_KEY`                  | `PF_KEY` 密钥管理                                      |
| `16` | `AF_NETLINK` / `AF_ROUTE` | 内核与用户态的 `netlink`；`AF_ROUTE` 是 `BSD` 兼容别名 |
| `17` | `AF_PACKET`               | 链路层原始帧                                           |
| `18` | `AF_ASH`                  | `Ash`                                                  |
| `19` | `AF_ECONET`               | `Acorn Econet`                                         |
| `20` | `AF_ATMSVC`               | `ATM` 交换虚电路                                       |
| `21` | `AF_RDS`                  | `Reliable Datagram Sockets`                            |
| `22` | `AF_SNA`                  | `SNA`                                                  |
| `23` | `AF_IRDA`                 | 红外                                                   |
| `24` | `AF_PPPOX`                | `PPPoE / L2TP` 等                                      |
| `25` | `AF_WANPIPE`              | `Wanpipe`                                              |
| `26` | `AF_LLC`                  | `IEEE 802.2 LLC`                                       |
| `27` | `AF_IB`                   | `InfiniBand`                                           |
| `28` | `AF_MPLS`                 | `MPLS`                                                 |
| `29` | `AF_CAN`                  | `CAN` 总线                                             |
| `30` | `AF_TIPC`                 | 集群内通信                                             |
| `31` | `AF_BLUETOOTH`            | 蓝牙                                                   |
| `32` | `AF_IUCV`                 | `z/VM IUCV`                                            |
| `33` | `AF_RXRPC`                | `RxRPC`                                                |
| `34` | `AF_ISDN`                 | `mISDN`                                                |
| `35` | `AF_PHONET`               | `Phonet`                                               |
| `36` | `AF_IEEE802154`           | `IEEE 802.15.4`                                        |
| `37` | `AF_CAIF`                 | `CAIF`                                                 |
| `38` | `AF_ALG`                  | 内核加密算法接口                                       |
| `39` | `AF_NFC`                  | `NFC`                                                  |
| `40` | `AF_VSOCK`                | 虚拟机与宿主机通信                                     |
| `41` | `AF_KCM`                  | `Kernel Connection Multiplexor`                        |
| `42` | `AF_QIPCRTR`              | `Qualcomm IPC Router`                                  |
| `43` | `AF_SMC`                  | `Shared Memory Communications`，地址仍用 `AF_INET`     |
| `44` | `AF_XDP`                  | `AF_XDP`，用户态直接收发网卡帧                         |
| `45` | `AF_MCTP`                 | `Management Component Transport Protocol`              |

日常最常用的是 `AF_INET`、`AF_INET6`、`AF_UNIX`、`AF_NETLINK`、`AF_PACKET`。某个值能否用，还取决于内核是否编译了对应协议模块；未注册时 `socket()` 返回 `-EAFNOSUPPORT`

## Linux socket协议族子协议

### protocol

`protocol` 的取值由 `domain` 决定，没有一份全局枚举。`0` 表示该 `type` 的默认协议

`AF_INET` / `AF_INET6` 使用 `include/uapi/linux/in.h` 里的 `IP` 协议号：

| 值    | 宏                | 含义                               | 常见搭配                                          |
| :---- | :---------------- | :--------------------------------- | :------------------------------------------------ |
| `0`   | `IPPROTO_IP`      | 默认协议                           | `SOCK_STREAM` 得到 `TCP`，`SOCK_DGRAM` 得到 `UDP` |
| `1`   | `IPPROTO_ICMP`    | `ICMP`                             | `SOCK_RAW`                                        |
| `6`   | `IPPROTO_TCP`     | `TCP`                              | `SOCK_STREAM`                                     |
| `17`  | `IPPROTO_UDP`     | `UDP`                              | `SOCK_DGRAM`                                      |
| `33`  | `IPPROTO_DCCP`    | `DCCP`                             | `SOCK_DCCP`                                       |
| `41`  | `IPPROTO_IPV6`    | `IPv6` 封装                        | 隧道                                              |
| `47`  | `IPPROTO_GRE`     | `GRE`                              | `SOCK_RAW`                                        |
| `50`  | `IPPROTO_ESP`     | `IPsec ESP`                        | `SOCK_RAW`                                        |
| `51`  | `IPPROTO_AH`      | `IPsec AH`                         | `SOCK_RAW`                                        |
| `58`  | `IPPROTO_ICMPV6`  | `ICMPv6`                           | `AF_INET6` + `SOCK_RAW`                           |
| `132` | `IPPROTO_SCTP`    | `SCTP`                             | `SOCK_STREAM` 或 `SOCK_SEQPACKET`                 |
| `136` | `IPPROTO_UDPLITE` | `UDP-Lite`                         | `SOCK_DGRAM`                                      |
| `255` | `IPPROTO_RAW`     | 原始 `IP` 包，内核不自动加 `IP` 头 | `SOCK_RAW`                                        |
| `262` | `IPPROTO_MPTCP`   | `Multipath TCP`                    | `SOCK_STREAM`                                     |

同一文件里还有 `IPPROTO_IGMP`、`IPPROTO_PIM`、`IPPROTO_L2TP`、`IPPROTO_MPLS`、`IPPROTO_SMC` 等，数值就是 `IP` 头里的协议字段

`AF_NETLINK` 的 `protocol` 是 `netlink` 协议号，定义在 `include/uapi/linux/netlink.h`，`type` 一般用 `SOCK_RAW`：

| 值   | 宏                       | 含义                            |
| :--- | :----------------------- | :------------------------------ |
| `0`  | `NETLINK_ROUTE`          | 路由、网卡、地址                |
| `2`  | `NETLINK_USERSOCK`       | 用户态之间通信                  |
| `4`  | `NETLINK_SOCK_DIAG`      | `socket` 诊断                   |
| `6`  | `NETLINK_XFRM`           | `IPsec` 策略                    |
| `9`  | `NETLINK_AUDIT`          | 审计                            |
| `11` | `NETLINK_CONNECTOR`      | 进程事件等                      |
| `12` | `NETLINK_NETFILTER`      | `netfilter`                     |
| `15` | `NETLINK_KOBJECT_UEVENT` | 设备热插拔事件                  |
| `16` | `NETLINK_GENERIC`        | `generic netlink`，如 `nl80211` |

`AF_PACKET` 的 `protocol` 是以太网类型（`EtherType`），并且要用网络字节序，例如 `htons(ETH_P_IP)`、`htons(ETH_P_ALL)`

`AF_UNIX` 没有下层协议，`protocol` 填 `0`

`AF_BLUETOOTH`、`AF_CAN`、`AF_ALG`、`AF_VSOCK`、`AF_XDP` 各自有独立的协议常量，定义在对应的 `include/uapi/linux/*.h` 里

## 参考文档

[Release v7.3 · torvalds/linux · GitHub](https://github.com/torvalds/linux/releases/tag/v7.3)
