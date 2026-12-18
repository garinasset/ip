import ipaddress
from typing import Annotated

from pydantic import AfterValidator, IPvAnyAddress


def reject_scope_id(
    ip: ipaddress.IPv4Address | ipaddress.IPv6Address,
) -> ipaddress.IPv4Address | ipaddress.IPv6Address:
    if isinstance(ip, ipaddress.IPv6Address) and ip.scope_id is not None:
        raise ValueError("IPv6 地址不支持区域标识符")
    return ip


IPAddress = Annotated[IPvAnyAddress, AfterValidator(reject_scope_id)]
