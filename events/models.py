
from django.db import models
from django.db.models import Case, When, Value, F
from django.urls import reverse
from django.utils.text import slugify

from participants.models import Participant


class Event(models.Model):
    title = models.CharField(
        max_length=255,
        verbose_name="Название"
    )

    date = models.DateField(
        verbose_name="Дата"
    )

    max_seats = models.IntegerField(
        verbose_name="Максимум мест"
    )

    slug = models.SlugField(
        max_length=255,
        unique=True,
        blank=True,
        verbose_name="URL-адрес"
    )

    capacity_type = models.GeneratedField(
        expression=Case(
            When(max_seats__gte=100, then=Value("Крупное")),
            When(max_seats__gte=50, then=Value("Среднее")),
            default=Value("Небольшое"),
            output_field=models.CharField(),
        ),
        output_field=models.CharField(max_length=20),
        db_persist=True,
        verbose_name="Категория по вместимости"
    )

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)

            if not base_slug:
                base_slug = "event"

            candidate = base_slug
            counter = 2

            while Event.objects.filter(
                slug=candidate
            ).exclude(pk=self.pk).exists():
                candidate = f"{base_slug}-{counter}"
                counter += 1

            self.slug = candidate

        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse(
            "events:event_detail",
            kwargs={"slug": self.slug}
        )

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Мероприятие"
        verbose_name_plural = "Мероприятия"
        ordering = ['date', 'title']


class TicketQuerySet(models.QuerySet):

    def booked(self):
        return self.filter(
            status=self.model.Status.BOOKED
        )

    def paid(self):
        return self.filter(
            status=self.model.Status.PAID
        )

    def cancelled(self):
        return self.filter(
            status=self.model.Status.CANCELLED
        )

    def active(self):
        return self.filter(
            status__in=[
                self.model.Status.BOOKED,
                self.model.Status.PAID,
            ]
        )

    def for_date(self, selected_date):
        return self.filter(
            event__date=selected_date
        )

    def for_event(self, event_id):
        return self.filter(
            event_id=event_id
        )


class TicketManager(
    models.Manager.from_queryset(TicketQuerySet)
):
    pass


class Ticket(models.Model):

    class Status(models.TextChoices):
        BOOKED = 'забронирован', 'Забронирован'
        PAID = 'оплачен', 'Оплачен'
        CANCELLED = 'отменён', 'Отменён'

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='tickets',
        verbose_name="Мероприятие"
    )

    participant = models.ForeignKey(
        Participant,
        on_delete=models.CASCADE,
        related_name='tickets',
        verbose_name="Участник"
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.BOOKED,
        verbose_name="Статус"
    )

    number = models.CharField(
        max_length=50,
        unique=True,
        verbose_name="Номер билета"
    )

    objects = TicketManager()

    def __str__(self):
        return f"{self.number} - {self.participant.name}"

    class Meta:
        verbose_name = "Билет"
        verbose_name_plural = "Билеты"
        ordering = ['number']
