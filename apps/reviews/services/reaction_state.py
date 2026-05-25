class HotelReactionQueryService:
    @staticmethod
    def get_state(user, hotel):
        return {
            "likes_count": hotel.reactions.filter(is_like=True).count(),
            "dislikes_count": hotel.reactions.filter(is_like=False).count(),
            "user_reaction": hotel.reactions.filter(user=user).first()
        }
