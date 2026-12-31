import re
EMPTY = {"", "-", "…", "无", "已看", "已完成", "完成", "已检查", "已学习",
         "通过", "看完", "已看完", "待查", "待补", "待看", "未核实", "待审核", "暂无", "未看", "不适用", "略", "todo", "ok"}

def detail(t):
    if not isinstance(t, str):
        return False
    s = re.sub(r"[\W_\d]+", "", t.casefold())
    return len(s) > 1 and s not in EMPTY and not s.startswith(("待填写","未核实","占位","未观看","待复查","待确认"))


