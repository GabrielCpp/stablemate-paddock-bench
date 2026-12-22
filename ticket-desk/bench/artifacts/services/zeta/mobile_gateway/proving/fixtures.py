from ostler.servicebook import fixture
from services.third_party.company_sign_in.actors import customer
from services.zeta.mobile_gateway.model.shelf import Article, Attachment, Device


@fixture(Article)
def a_help_article():
    from services.zeta.mobile_gateway.articles import ArticlesFound, SearchArticles

    found = yield SearchArticles.by(customer, expect=ArticlesFound, query="password")
    return found.articles[0]


@fixture(Article)
def an_article_they_rated():
    from services.zeta.mobile_gateway.articles import ArticleRated, ArticlesFound, RateArticle, SearchArticles

    found = yield SearchArticles.by(customer, expect=ArticlesFound, query="vpn")
    yield RateArticle.by(customer, expect=ArticleRated, article_id=found.articles[0]["id"], helpful=True)
    return found.articles[0]


@fixture(Attachment)
def a_promised_file():
    from services.zeta.mobile_gateway.files import PromiseUpload, UploadPromised

    promised = yield PromiseUpload.by(
        customer, expect=UploadPromised, file_name="badge.png", content_type="image/png", size="2048")
    return promised.attachment


@fixture(Device)
def a_lent_device():
    from services.zeta.mobile_gateway.assets import ListMyAssets, MyDevices

    lent = yield ListMyAssets.by(customer, expect=MyDevices)
    return lent.assets[0]
