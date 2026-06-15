# apps/bidding/serializers.py
from rest_framework import serializers
from .models import Bid, BidNegotiation
from apps.jobs.models import Job

class BidSerializer(serializers.ModelSerializer):
    """Serializer for listing/retrieving bids"""
    
    provider_name = serializers.CharField(source='provider.get_full_name', read_only=True)
    provider_email = serializers.EmailField(source='provider.email', read_only=True)
    provider_rating = serializers.SerializerMethodField()
    job_title = serializers.CharField(source='job.title', read_only=True)
    can_be_accepted = serializers.BooleanField(read_only=True)
    can_be_withdrawn = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Bid
        fields = [
            'id', 'job', 'job_title', 'provider', 'provider_name', 
            'provider_email', 'provider_rating', 'amount', 'delivery_time_days',
            'proposal', 'attachment', 'status', 'includes_materials',
            'includes_travel', 'warranty_months', 'created_at',
            'can_be_accepted', 'can_be_withdrawn'
        ]
        read_only_fields = ['provider', 'status', 'created_at', 'updated_at']
    
    def get_provider_rating(self, obj):
        if hasattr(obj.provider, 'provider_profile'):
            return float(obj.provider.provider_profile.rating_avg)
        return 0.0


class CreateBidSerializer(serializers.ModelSerializer):
    """Serializer for creating a new bid"""
    
    class Meta:
        model = Bid
        fields = [
            'job', 'amount', 'delivery_time_days', 'proposal',
            'attachment', 'includes_materials', 'includes_travel',
            'warranty_months'
        ]
    
    def validate_job(self, value):
        """Validate that job is open for bidding"""
        if value.status != 'open':
            raise serializers.ValidationError("This job is no longer accepting bids.")
        
        # Check if job has a hired provider already
        if value.hired_provider:
            raise serializers.ValidationError("This job already has a hired provider.")
        
        return value
    
    def validate(self, data):
        """Cross-field validation"""
        # Ensure amount is reasonable (can add more logic)
        if data['amount'] <= 0:
            raise serializers.ValidationError({"amount": "Bid amount must be greater than 0."})
        
        return data
    
    def create(self, validated_data):
        """Create bid with current user as provider"""
        request = self.context.get('request')
        validated_data['provider'] = request.user
        
        # Check if provider already bid on this job
        existing_bid = Bid.objects.filter(
            job=validated_data['job'],
            provider=request.user
        ).first()
        
        if existing_bid:
            raise serializers.ValidationError(
                "You have already placed a bid on this job."
            )
        
        return super().create(validated_data)


class UpdateBidSerializer(serializers.ModelSerializer):
    """Serializer for updating a bid (only before it's responded to)"""
    
    class Meta:
        model = Bid
        fields = [
            'amount', 'delivery_time_days', 'proposal',
            'attachment', 'includes_materials', 'includes_travel',
            'warranty_months'
        ]
    
    def validate(self, data):
        if self.instance.status != 'pending':
            raise serializers.ValidationError(
                "Cannot update bid once it has been responded to."
            )
        return data


class AcceptBidSerializer(serializers.Serializer):
    """Serializer for accepting a bid"""
    
    hire_message = serializers.CharField(
        required=False,
        allow_blank=True,
        help_text="Optional message to the provider"
    )


class BidNegotiationSerializer(serializers.ModelSerializer):
    """Serializer for bid negotiations"""
    
    sender_name = serializers.CharField(source='sender.get_full_name', read_only=True)
    
    class Meta:
        model = BidNegotiation
        fields = ['id', 'bid', 'sender', 'sender_name', 'message', 
                  'proposed_amount', 'proposed_delivery_days', 'created_at', 'is_read']
        read_only_fields = ['sender', 'created_at', 'is_read']


class CreateNegotiationSerializer(serializers.ModelSerializer):
    """Serializer for starting/continuing negotiation"""
    
    class Meta:
        model = BidNegotiation
        fields = ['message', 'proposed_amount', 'proposed_delivery_days']
    
    def validate(self, data):
        bid = Bid.objects.get(id=self.context['bid_id'])
        
        # Only customer or the bidding provider can negotiate
        user = self.context['request'].user
        
        if not (bid.job.customer == user or bid.provider == user):
            raise serializers.ValidationError(
                "You are not authorized to negotiate on this bid."
            )
        
        # Only pending bids can be negotiated
        if bid.status != 'pending':
            raise serializers.ValidationError(
                "Cannot negotiate on a bid that has been accepted or rejected."
            )
        
        return data
    
    def create(self, validated_data):
        validated_data['sender'] = self.context['request'].user
        validated_data['bid_id'] = self.context['bid_id']
        return super().create(validated_data)