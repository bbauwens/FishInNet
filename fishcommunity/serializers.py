from rest_framework import serializers
from .models import AnglerPost, ConservationInfo

class AnglerPostSerializer(serializers.ModelSerializer):
    angler = serializers.StringRelatedField(read_only=True)  #  Display the username instead of the ID
    class Meta:
        model = AnglerPost
        fields = ['id', 'angler', 'title', 'fish_species', 'lake_name', 'baits_used', 'weather_conditions', 'location', 'created_at', 'description', 'update_at']

class ConservationInfoSerializer(serializers.ModelSerializer):
    created_by = serializers.StringRelatedField(read_only=True)  # Display the username instead of the ID
    class Meta:
        model = ConservationInfo
        fields = ['id', 'title', 'description', 'date', 'location', 'created_by', 'created_at']