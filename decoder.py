from fileToPackage import fileToPackage
from requests import get, post
from os import walk
from time import sleep
from bs4 import BeautifulSoup

def read(filePath):
    try:
        file = open(filePath, "r", encoding="utf-8")
        return file.read()
    except Exception as e:
        return False

def getAllPHPFiles(path: str) -> list:
    fullpaths = []
    if path[len(path) - 1] == "/":
        path = path[: len(path) - 1]
    for root, dirs, files in walk(path):
        for file in files:
            if file.endswith(".php"):
                fullpaths.append(root + "/" + file)

    return fullpaths
def upload(path: str, start=0) -> None:
    """
    批量上传解密
    Args:
        start: 初始文件[如果出现中断可以根据返回的初始值手动设置]
        path: 批量上传的路径

    Returns:

    """
    fullpaths = getAllPHPFiles(path)
    failUploadFilesIndex = []
    if path[len(path) - 1] == "/":
        path = path[: len(path) - 1]
    for index in range(start, len(fullpaths)):
        uploadFilename = fullpaths[index].replace(path + "/", "").replace("/", "-_")
        package = fileToPackage(read("upload.txt").replace("{{payload}}", read(fullpaths[index])).replace("{{filename}}", uploadFilename))
        res = post("https://" + package[0], headers=package[2], data=package[3])
        if res:
            print(f"[+] {uploadFilename} 上传完成")
        else:
            failUploadFilesIndex.append(index)
            print(f"[x] {fullpaths[index]} 上传失败, 正在等待重新上传, 如不等待请手动上传")

    if len(failUploadFilesIndex) != 0:
        print("[!] 正在重新上传文件")
        while True:
            if len(failUploadFilesIndex) == 0:
                print("[+] 上传任务已完成")
                break
            else:
                for index in failUploadFilesIndex:
                    uploadFilename = fullpaths[index].replace(path + "/", "").replace("/", "-_")
                    package = fileToPackage(read("upload.txt").replace("{{payload}}", read(fullpaths[index])).replace("{{filename}}", uploadFilename))
                    res = post("https://" + package[0], headers=package[2], data=package[3])

                    if res:
                        failUploadFilesIndex.remove(index)
                        print(f"[+] {uploadFilename} 上传完成")
                    else:
                        print(f"[x] {uploadFilename} 上传失败, 等待1秒后继续")
                        sleep(1)
    else:
        print("[+] 上传任务已完成")

def change(oldPath: str, newPath: str) -> None:
    """
    需要自行下载压缩包
    Args:
        oldPath: 被替换的路径
        newPath: 解密后的文件路径

    Returns:

    """
    if oldPath[len(oldPath) - 1] == "/":
        oldPath = oldPath[: len(oldPath) - 1]
    for root, dirs, files in walk(newPath):
        for file in files:
            with open(oldPath + file.replace("-_", "/"), "w", encoding="utf-8") as oFile:
                oFile.write(read(root + "/" + file))

def delFiles(page: int) -> None:
    """
    删除历史解密代码
    Args:
        page: 总页数

    Returns:

    """
    for i in range(page):
        sleep(1)
        # 获取页面内容
        values = []
        package = fileToPackage(read("getValues.txt"))
        res = get("https://" + package[0], headers=package[2], data=package[3], timeout=5)
        if res.status_code == 200:
            soup = BeautifulSoup(res.text, 'html.parser')
            input_tags = soup.find_all('input', {'type': 'checkbox', 'name': 'file[]'})
            values = [tag.get('value') for tag in input_tags]

        print(values)

        # 拼接需要删除的id
        payload = ""
        for value in values:
            payload = payload + "&file%5B%5D=" + value
        payload = payload[1:]

        # 删除内容
        delete = fileToPackage(read("delete.txt").replace("{{payload}}", payload))
        deleteRes = post("https://" + delete[0], headers=delete[2], data=delete[3], timeout=5)
        if deleteRes.status_code == 200 and values != []:
            print("删除成功")
        else:
            print("网络错误, 请稍等")
            break

if __name__ == '__main__':
    pass
    # 批量上传
    # upload("/xxx/xxx/xxx")

    # 清空网站的历史解密文件
    # delFiles(14)

    # 替换解密后的文件
    # change("加密代码绝对路径", "解密代码绝对路径")