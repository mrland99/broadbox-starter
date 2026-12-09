from decimal import Decimal


def cost(request, public):
    """Each experiment costs 1 credit. In the nozzle-camera version, each move marked to take a photo adds a quarter
    of a credit (up to the most photos one experiment may take); the photo taken where the nozzle ends is free. In
    the other versions every experiment costs 1 credit."""
    if not public.get("nozzle_camera"):
        return 1
    marked = sum(1 for m in request.get("moves", []) if isinstance(m, dict) and m.get("photo") is True)
    marked = min(marked, int(public.get("ncam_max_photos", marked)))
    return Decimal(4 + marked) / Decimal(4)
