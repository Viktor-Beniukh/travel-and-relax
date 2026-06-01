import io

import pytest

from datetime import date, timedelta
from PIL import Image
from decimal import Decimal

from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth import get_user_model
from django.utils import timezone

from apps.blog.models import Post, Comment
from apps.booking.models import Booking
from apps.destinations.models import Country, Destination, Hotel, Room, HotelImage, RoomImage
from apps.payments.models import Payment, RefundGroup
from apps.pricing.models import RoomDiscount, SeasonalPrice
from apps.reviews.models import HotelReview

User = get_user_model()


@pytest.fixture
def country(db):
    return Country.objects.create(
        name="Ukraine",
        slug="ukraine",
        code="UA",
    )


@pytest.fixture
def destination(db, country):
    return Destination.objects.create(
        name="Bukovel",
        slug="bukovel",
        country=country,
        is_active=True,
    )


@pytest.fixture
def hotel(db, destination):
    return Hotel.objects.create(
        name="Test Hotel",
        slug="test-hotel",
        address="Main Street 1",
        stars=4,
        destination=destination,
        is_active=True,
    )


@pytest.fixture
def uploaded_image():
    file = io.BytesIO()

    image = Image.new("RGB", (100, 100), color="white")
    image.save(file, "JPEG")
    file.seek(0)

    return SimpleUploadedFile(
        "test.jpg",
        file.read(),
        content_type="image/jpeg",
    )


@pytest.fixture
def hotel_image(db, hotel):
    file = io.BytesIO()

    image = Image.new("RGB", (100, 100), color="white")
    image.save(file, "JPEG")
    file.seek(0)

    return HotelImage.objects.create(
        hotel=hotel,
        is_main=True,
        image=SimpleUploadedFile(
            "hotel.jpg",
            file.read(),
            content_type="image/jpeg",
        ),
    )


@pytest.fixture
def room(db, hotel):
    return Room.objects.create(
        name="Test Room",
        slug="test-room",
        capacity=3,
        hotel=hotel,
        price_per_night=Decimal("100.00"),
        is_available=True
    )


@pytest.fixture
def room_image(db, room):
    file = io.BytesIO()

    image = Image.new("RGB", (100, 100), color="white")
    image.save(file, "JPEG")
    file.seek(0)

    return RoomImage.objects.create(
        room=room,
        is_main=True,
        image=SimpleUploadedFile(
            "room.jpg",
            file.read(),
            content_type="image/jpeg",
        ),
    )


@pytest.fixture
def user(db, django_user_model):
    return django_user_model.objects.create_user(
        username="testuser",
        email="test@test.com",
        password="testpass123",
    )


@pytest.fixture
def other_user(db, django_user_model):
    return django_user_model.objects.create_user(
        username="other_user",
        email="other@test.com",
        password="testpass123",
    )


@pytest.fixture
def another_user(db, django_user_model):
    return django_user_model.objects.create_user(
        username="test_other_user",
        email="other_user@test.com",
        password="outhertestpass123",
    )


@pytest.fixture
def booking(db, room):
    base = date(2026, 5, 1)

    return Booking.objects.create(
        room=room,
        email="guest@user.com",
        full_name="Guest User",
        check_in=base + timedelta(days=10),
        check_out=base + timedelta(days=13),
        total_price=Decimal("300.00"),
        price_per_night_snapshot=Decimal("100.00"),
        status=Booking.Status.PENDING,
        payment_status=Booking.PaymentStatus.PENDING,
    )


@pytest.fixture
def booking_user(db, room, user):
    base = date(2026, 5, 1)

    return Booking.objects.create(
        room=room,
        user=user,
        email="",
        full_name="",
        check_in=base + timedelta(days=3),
        check_out=base + timedelta(days=5),
        total_price=Decimal("300.00"),
        price_per_night_snapshot=Decimal("100.00"),
        status=Booking.Status.PENDING,
    )


@pytest.fixture
def payment_factory():
    def create_payment(booking, amount, status=Payment.PaymentStatus.SUCCEEDED):
        return Payment.objects.create(
            booking=booking,
            amount=amount,
            status=status,
        )

    return create_payment


@pytest.fixture
def booking_factory():

    def create_booking(
        room,
        status=Booking.Status.CONFIRMED,
        check_in=None,
        check_out=None,
    ):
        if check_in is None:
            check_in = timezone.localdate() + timedelta(days=10)

        if check_out is None:
            check_out = check_in + timedelta(days=3)

        return Booking.objects.create(
            room=room,
            email="guest@user.com",
            full_name="Guest User",
            check_in=check_in,
            check_out=check_out,
            total_price=Decimal("300.00"),
            status=status,
        )

    return create_booking


@pytest.fixture
def room_factory():
    def create_room(hotel):
        return Room.objects.create(
            name="Test Room 2",
            slug="test-room-2",
            capacity=3,
            hotel=hotel,
            price_per_night=Decimal("100.00"),
            is_available=True
        )

    return create_room


@pytest.fixture
def refund_group(db, booking):
    return RefundGroup.objects.create(
        booking=booking,
        refund_amount=Decimal("50.00")
    )


@pytest.fixture
def discount_percent(db, room):
    return RoomDiscount.objects.create(
        room=room,
        discount_type=RoomDiscount.DiscountType.PERCENT,
        value=Decimal("0.00"),
        is_active=True,
        priority=0
    )


@pytest.fixture
def seasonal(db, room):
    return SeasonalPrice.objects.create(
        room=room,
        date_from=date(2026, 7, 1),
        date_to=date(2026, 8, 31),
        price_multiplier=Decimal("1.50"),
    )


@pytest.fixture
def user_factory():

    counter = 0

    def create_user(**kwargs):
        nonlocal counter
        counter += 1

        return User.objects.create_user(
            email=kwargs.pop("email", f"user{counter}@test.com"),
            username=kwargs.pop("username", f"user{counter}"),
            password=kwargs.pop("password", "testpass123"),
            **kwargs,
        )

    return create_user


@pytest.fixture
def hotel_review(db, booking_user, hotel, user):
    return HotelReview.objects.create(
        user=user,
        booking=booking_user,
        hotel=hotel,
        rating=5
    )


@pytest.fixture
def post(db, user):
    return Post.objects.create(
        title="Test Title",
        owner=user,
        is_published=True
    )


@pytest.fixture
def post_factory():
    def create_post(user):
        return Post.objects.create(
            title="Test Post",
            owner=user,
            is_published=True
        )

    return create_post


@pytest.fixture
def post_comment_factory():
    def create_comment(post, other_user, is_approved=False):
        return Comment.objects.create(
            post=post,
            author=other_user,
            is_approved=is_approved
        )

    return create_comment
