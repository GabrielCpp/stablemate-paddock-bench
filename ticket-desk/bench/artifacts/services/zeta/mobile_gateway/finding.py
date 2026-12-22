from __future__ import annotations

from typing import Literal

from ostler.servicebook import Action, Carries, Condition, From, Gives
from services.zeta.mobile_gateway.model.shelf import StoredArticles, StoredAttachments, StoredDevices
from services.zeta.mobile_gateway.proving.fixtures import (
    a_help_article,
    a_lent_device,
    a_promised_file,
    an_article_they_rated,
)


class Gone(Gives):
    pass


class There(Gives):
    pass


class RatedBefore(Gives):
    pass


class FindArticle(Action):
    """Looks a published article up, and says whether this person rated it before."""

    type Outcome = Gone | RatedBefore | There
    stored: StoredArticles.Value = From(StoredArticles, code="knowledge/store/store.go::Get")
    article: Literal["published", "rated before", "no such article"] = Condition(
        {"published": a_help_article, "rated before": an_article_they_rated,
         "no such article": Carries(article_id="KB-999999")},
        code="knowledge/service/service.go::Get")
    source = "knowledge/service/service.go::Get"

    def result(self) -> FindArticle.Outcome:
        if self.stored == StoredArticles.Value.ABSENT or self.article == "no such article":
            return Gone()
        return RatedBefore() if self.article == "rated before" else There()


class FindDevice(Action):
    """Looks a device up for the person who holds it."""

    type Outcome = Gone | There
    stored: StoredDevices.Value = From(StoredDevices, code="asset/store/store.go::Get")
    device: Literal["lent to them", "no such device"] = Condition(
        {"lent to them": a_lent_device, "no such device": Carries(asset_id="AS-999999")},
        code="asset/service/service.go::Get")
    source = "asset/service/service.go::Get"

    def result(self) -> FindDevice.Outcome:
        if self.stored == StoredDevices.Value.ABSENT or self.device == "no such device":
            return Gone()
        return There()


class Promised(Gives):
    pass


class Clean(Gives):
    pass


class FindFile(Action):
    """Looks a file up for somebody who may see it, and says how far it came."""

    type Outcome = Gone | Promised | Clean
    stored: StoredAttachments.Value = From(StoredAttachments, code="attachment/store/store.go::Get")
    file: Literal["never sent", "clean", "somebody else's", "no such file"] = Condition(
        {"never sent": a_promised_file, "clean": Carries(attachment_id="AT-2"),
         "somebody else's": Carries(attachment_id="AT-1"), "no such file": Carries(attachment_id="AT-999999")},
        code="attachment/service/service.go::canSee")
    source = "attachment/service/service.go::load"

    def result(self) -> FindFile.Outcome:
        if self.stored == StoredAttachments.Value.ABSENT or self.file in ("somebody else's", "no such file"):
            return Gone()
        return Promised() if self.file == "never sent" else Clean()
