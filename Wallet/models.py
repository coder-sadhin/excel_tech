from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db.models import Index
from decimal import Decimal
import uuid
import os
import logging

logger = logging.getLogger(__name__)

def validate_image_file(value):
    """Validate receipt image file type and size."""
    if not value:  # Skip validation if no file is provided (since blank=True, null=True)
        return
    valid_extensions = ['.jpg', '.jpeg', '.png']
    max_size = 5 * 1024 * 1024  # 5MB
    ext = os.path.splitext(value.name)[1].lower()  # Get file extension (case-insensitive)
    if ext not in valid_extensions:
        raise ValidationError("Only JPG, JPEG, and PNG files are allowed.")
    if value.size > max_size:
        raise ValidationError("File size must not exceed 5MB.")


class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_created"
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_updated"
    )

    class Meta:
        abstract = True
        indexes = [
            Index(fields=['created_at']),
            Index(fields=['updated_at']),
        ]


class Wallet(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="wallet"
    )
    balance = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(0.00)]
    )

    class Meta:
        indexes = [
            Index(fields=['user']),
        ]

    def __str__(self):
        return f"{self.user.username}'s Wallet ({self.balance})"

    def deposit(self, amount, user=None, transaction_type="deposit", txn=None):
        """Atomically deposit money into the wallet."""
        from django.db import transaction
        with transaction.atomic():
            if amount <= 0:
                raise ValueError("Deposit amount must be positive")
            self.balance += amount
            self.save()
            if txn:
                # Update existing transaction
                txn.status = "completed"
                txn.created_by = user
                txn.save()
            else:
                # Create new transaction
                WalletTransaction.objects.create(
                    wallet=self,
                    user=self.user,
                    transaction_type=transaction_type,
                    amount=amount,
                    status="completed",
                    created_by=user
                )

    def withdraw(self, amount, user=None):
        """Atomically withdraw money from the wallet."""
        from django.db import transaction
        with transaction.atomic():
            if amount <= 0:
                raise ValueError("Withdrawal amount must be positive")
            if self.balance < amount:
                print('line 103',amount)
                raise ValueError("Insufficient balance")
            WalletTransaction.objects.create(
                wallet=self,
                user=self.user,
                transaction_type="withdraw",
                amount=amount,
                status="completed",
                created_by=user
            )
            
    def get_total_deposits(self):
        """Calculate total deposits (including refunds) from completed transactions."""
        from django.db.models import Sum
        total = self.transactions.filter(
            transaction_type__in=['deposit', 'refund'],
            status='completed'
        ).aggregate(total=Sum('amount'))['total']
        return total or Decimal('0.00')
    
       
    def get_total_withdrawals(self):
        """Calculate total withdrawals from completed transactions."""
        from django.db.models import Sum
        total = self.transactions.filter(
            transaction_type='withdraw',
            status='completed'
        ).aggregate(total=Sum('amount'))['total']
        return total or Decimal('0.00')
    
    def get_total_transactions(self):
        """Get total number of transactions."""
        return self.transactions.filter(status='completed').count()


class WalletTransaction(BaseModel):
    TRANSACTION_TYPE_CHOICES = [
        ("deposit", "Deposit"),
        ("withdraw", "Withdraw"),
        ("transfer", "Transfer"),
        ("refund", "Refund"),
    ]
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    ]

    wallet = models.ForeignKey(
        Wallet,
        on_delete=models.CASCADE,
        related_name="transactions"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="wallet_transactions"
    )
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPE_CHOICES)
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")
    transaction_id = models.CharField(max_length=20, unique=True, blank=True, help_text="Auto generated device reference number")

    class Meta:
        indexes = [
            Index(fields=['user', 'transaction_type']),
            Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.transaction_type} {self.amount} ({self.status})"
    
    def save(self, *args, **kwargs):
        """Custom save method to handle transaction logic, especially for withdrawals."""
        from django.db import transaction
        logger.debug(f"Saving WalletTransaction: {self.transaction_type} for user {self.user.username}, amount {self.amount}")
        try:
            with transaction.atomic():
                if self.transaction_type == "withdraw" and self.status == "completed":
                    # Validate and update wallet balance for withdrawals
                    if not self.wallet:
                        logger.error("WalletTransaction save failed: No wallet associated")
                        raise ValueError("Wallet must be set for withdrawal")
                    if self.amount <= 0:
                        logger.error("WalletTransaction save failed: Withdrawal amount must be positive")
                        raise ValueError("Withdrawal amount must be positive")
                    if self.wallet.balance < self.amount:
                        logger.error(f"WalletTransaction save failed: Insufficient balance ({self.wallet.balance} < {self.amount})")
                        raise ValueError("Insufficient balance")
                    self.wallet.balance -= self.amount
                    self.wallet.save()
                    logger.debug(f"Wallet balance updated to {self.wallet.balance} for withdrawal")
                elif self.transaction_type == "deposit" and self.status == "completed":
                    # For deposits, assume balance is updated elsewhere (e.g., Wallet.deposit or WalletTopUp.verify)
                    logger.debug("Deposit transaction, no balance update in WalletTransaction.save")


                # this section is only for development purpose
                    self.wallet.balance += self.amount
                    self.wallet.save()

                super().save(*args, **kwargs)
                logger.debug(f"WalletTransaction saved: {self.transaction_id}")
        except Exception as e:
            logger.error(f"WalletTransaction save failed: {str(e)}")
            raise


class WalletTopUp(BaseModel):
    PAYMENT_METHOD_CHOICES = [
        ("mobile_banking", "Mobile Banking"),
        ("bank_transfer", "Bank Transfer"),
    ]
    MOBILE_BANK_CHOICES = [
        ("bkash", "Bkash"),
        ("rocket", "Rocket"),
        ("nogod", "Nogod"),
    ]
    PAYMENT_STATUS_CHOICES = [
        ("pending", "Pending Verification"),
        ("verified", "Verified"),
        ("rejected", "Rejected"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="wallet_topups"
    )
    wallet = models.ForeignKey(
        Wallet,
        on_delete=models.CASCADE,
        related_name="topups"
    )
    transaction = models.OneToOneField(
        WalletTransaction,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="topup"
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    mobile_bank = models.CharField(max_length=20, choices=MOBILE_BANK_CHOICES, blank=True, null=True)
    mobile_account_number = models.CharField(max_length=50, blank=True, null=True)
    reference_id = models.CharField(max_length=50, blank=True, null=True)
    bank_name = models.CharField(max_length=100, blank=True, null=True)
    account_holder_name = models.CharField(max_length=100, blank=True, null=True)
    bank_account_number = models.CharField(max_length=50, blank=True, null=True)
    receipt_image = models.ImageField(
        upload_to="wallet_receipts/",
        blank=True,
        null=True,
        validators=[validate_image_file]
    )
    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default="pending"
    )
    transaction_reference = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        indexes = [
            Index(fields=['user', 'payment_status']),
            Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.user.username} TopUp {self.amount} ({self.payment_status})"

    def verify(self, user=None, save=True):
        """Mark top-up as verified and create transaction."""
        from django.db import transaction
        logger.debug(f"Verifying top-up for user {self.user.username}, amount {self.amount}")
        try:
            with transaction.atomic():
                if save != False:
                    if self.payment_status != "pending":
                        logger.error(f"Top-up verification failed: Status is {self.payment_status}, expected 'pending'")
                        raise ValueError("Only pending top-ups can be verified")
                if not self.wallet or not self.user:
                    logger.error("Top-up verification failed: Wallet or user is missing")
                    raise ValueError("Wallet and user must be set")
                if not self.transaction:
                    logger.debug("Creating new WalletTransaction")
                    # Create WalletTransaction first
                    txn = WalletTransaction.objects.create(
                        wallet=self.wallet,
                        user=self.user,
                        transaction_type="deposit",
                        amount=self.amount,
                        status="pending",  # Set to pending, deposit will complete it
                        created_by=user
                    )
                    # Link transaction
                    self.transaction = txn
                    logger.debug(f"Created transaction {txn.transaction_id}")
                    # Deposit and update transaction
                    self.wallet.deposit(
                        amount=self.amount,
                        user=user,
                        transaction_type="deposit",
                        txn=txn
                    )
                    logger.debug("Deposit completed")
                # Update payment status
                self.payment_status = "verified"
                
                logger.debug("Top-up verified successfully")
        except Exception as e:
            logger.error(f"Top-up verification failed: {str(e)}")
            raise

    def reject(self, user=None):
        logger.debug(f"Rejecting top-up for user {self.user.username}, amount {self.amount}")
        self.payment_status = "rejected"
        self.save()
        logger.debug("Top-up rejected successfully")

    def save(self, *args, **kwargs):
        """Custom save method to trigger verify on status change to 'verified'."""
        from django.db import transaction
        logger.debug(f"Saving WalletTopUp for user {self.user.username}, amount {self.amount}, status {self.payment_status}")
        try:
            with transaction.atomic():
                # Check if this is an update (not a new instance)
                if self.pk:
                    old_instance = WalletTopUp.objects.get(pk=self.pk)
                    if old_instance.payment_status == self.payment_status:
                        return
                    # Trigger verify only if status is changing to 'verified'
                    if old_instance.payment_status != "verified" and self.payment_status == "verified":
                        logger.debug("Status changed to 'verified', triggering verify")
                        self.verify(user=self.updated_by, save=False)
                super().save(*args, **kwargs)
                logger.debug("WalletTopUp saved successfully")
        except Exception as e:
            logger.error(f"WalletTopUp save failed: {str(e)}")
            raise
