from apps.reviews.models import HotelReaction


class HotelReactionService:
    @staticmethod
    def toggle(user, hotel, is_like):
        reaction = HotelReaction.objects.filter(
            user=user,
            hotel=hotel
        ).first()

        # create
        if reaction is None:
            HotelReaction.objects.create(
                user=user,
                hotel=hotel,
                is_like=is_like
            )
            return None

        # delete (same click)
        if reaction.is_like == is_like:
            reaction.delete()
            return None

        # switch
        reaction.is_like = is_like
        reaction.save(update_fields=["is_like"])

        return reaction
