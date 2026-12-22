from ostler.servicebook import Unseen

from services.claims_api.claims.model.claims import Claim

unread_claims = Unseen(Claim, kind="runtime", why="No call reads a filed claim back yet.")
