import scrapy


class TangshiSpider(scrapy.Spider):
    name = "tangshi"
    allowed_domains = ["www.bspider.top"]
    start_urls = ["http://www.bspider.top/gushiwen/ts"]

    def parse(self, response):
        # ① 定位列表中的诗词节点；本实验只处理前10首。
        rows = response.xpath("//div[@class='typecont']//span")[:10]
        print("列表节点数：", len(rows))

        for row in rows:
            # ② 在当前row内部取值，不能重新从整张response中取第一条。
            name = row.xpath("a/text()").get()
            author = row.xpath("text()").get()
            if author is not None:
                author = author.replace("(", "").replace(")", "")
            print(name, author)
