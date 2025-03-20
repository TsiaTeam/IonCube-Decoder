"""
将文件转为requests可以发送的数据包格式
"""

def stringToDict(string: str, splitType: str):
    for i in range(len(string)):
        if string[i] == ':' and string[i + 1] != ' ':
            string = string[:i + 1] + ' ' + string[i + 1:]
    string = string.split(splitType)
    mid = {}
    for i in string:
        mid[i[: i.find(":")]] = i[i.find(":") + 2:]

    return mid

def fileToPackage(file: str):
    packageRowCount = len(file.split("\n"))
    headers = {}
    datas = ""
    headersCount = datasCount = 0
    urlHost = urlPath = requestType = ""
    # 数据包headers生成
    for i in file.split("\n"):
        if i == "":
            headersCount += 1
            break
        if headersCount == 0:
            requestType = i[: i.find(" ")].lower()
            urlPath = i[i.find(" ") + 1: i.rfind(" ")]
        elif i.find("Host:") != -1:
            urlHost = i[i.find(":") + 2 if i[i.find(':') + 1] == ' ' else i.find(':') + 1:]
        else:
            _headers = stringToDict(i, "\n")
            headers = dict(headers, **_headers)
        headersCount += 1

    # 数据包datas生成
    for i in file.split("\n"):
        if datasCount >= headersCount:
            datas += i
            if datasCount != packageRowCount - 1:
                datas += "\n"
        datasCount += 1
    return urlHost + urlPath, requestType, headers, datas

def genHeaders(file: str):
    res = fileToPackage(file)
    return res[0], res[1], res[2]

# 生成数据包中的POST数据
def genDatas(file: str):
    res = fileToPackage(file)
    return res[3]

if __name__ == '__main__':
    pass