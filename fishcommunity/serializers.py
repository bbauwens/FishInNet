from rest_framework import serializers
from .models import AnglerPost, ConservationInfo

class AnglerPostSerializer(serializers.ModelSerializer):
    angler = serializers.StringRelatedField(read_only=True)  #  Display the username instead of the ID
    class Meta:
        model = AnglerPost
        fields = ['id', 'angler', 'title', 'fish_species', 'lake_name', 'baits_used', 'weather_conditions', 'created_at', 'description', 'update_at']
    def to_representation(self, instance):
        data = super().to_representation(instance)
        if instance.location_privacy == 'general':
            data.pop('lake_name', None)

        elif instance.location_privacy != 'specific':
            data.pop('lake_name', None)
            data.pop('location', None)

        return data

class ConservationInfoSerializer(serializers.ModelSerializer):
    created_by = serializers.StringRelatedField(read_only=True)  # Display the username instead of the ID
    class Meta:
        model = ConservationInfo
        fields = ['id', 'title', 'description', 'date', 'created_by', 'created_at']