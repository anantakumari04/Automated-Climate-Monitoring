from django.contrib import admin
from django.utils.html import format_html
from .models import ClimateData, Alert, WeatherStation, UserProfile


@admin.register(ClimateData)
class ClimateDataAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'temperature', 'humidity', 'soil_moisture', 'air_quality', 'location', 'is_critical_display']
    list_filter = ['air_quality', 'location', 'timestamp']
    search_fields = ['location', 'air_quality']
    readonly_fields = ['timestamp']
    ordering = ['-timestamp']
    
    def is_critical_display(self, obj):
        if obj.is_critical():
            return format_html('<span style="color: red; font-weight: bold;">CRITICAL</span>')
        return format_html('<span style="color: green;">Normal</span>')
    is_critical_display.short_description = 'Status'
    
    fieldsets = (
        ('Climate Data', {
            'fields': ('timestamp', 'location')
        }),
        ('Temperature & Humidity', {
            'fields': ('temperature', 'humidity')
        }),
        ('Precipitation & Soil', {
            'fields': ('rainfall', 'soil_moisture')
        }),
        ('Air & Environment', {
            'fields': ('air_quality', 'light_intensity', 'wind_speed', 'pressure')
        }),
    )


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ['alert_type', 'severity', 'message_short', 'is_active', 'created_at', 'resolved_at']
    list_filter = ['alert_type', 'severity', 'is_active', 'created_at']
    search_fields = ['message', 'alert_type']
    readonly_fields = ['created_at', 'resolved_at']
    ordering = ['-created_at']
    
    def message_short(self, obj):
        return obj.message[:50] + '...' if len(obj.message) > 50 else obj.message
    message_short.short_description = 'Message'
    
    actions = ['mark_as_resolved', 'mark_as_active']
    
    def mark_as_resolved(self, request, queryset):
        from django.utils import timezone
        queryset.update(is_active=False, resolved_at=timezone.now())
        self.message_user(request, f'{queryset.count()} alerts marked as resolved.')
    mark_as_resolved.short_description = 'Mark selected alerts as resolved'
    
    def mark_as_active(self, request, queryset):
        queryset.update(is_active=True, resolved_at=None)
        self.message_user(request, f'{queryset.count()} alerts marked as active.')
    mark_as_active.short_description = 'Mark selected alerts as active'


@admin.register(WeatherStation)
class WeatherStationAdmin(admin.ModelAdmin):
    list_display = ['name', 'location', 'latitude', 'longitude', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'location']
    ordering = ['name']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'farm_name', 'location', 'phone', 'is_farmer', 'created_at']
    list_filter = ['is_farmer', 'created_at']
    search_fields = ['user__username', 'farm_name', 'location']
    ordering = ['user__username']
    
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'is_farmer')
        }),
        ('Farm Details', {
            'fields': ('farm_name', 'location', 'phone')
        }),
    )


# Customize admin site
admin.site.site_header = "Smart Agriculture Admin"
admin.site.site_title = "Smart Agriculture"
admin.site.index_title = "Climate Monitoring System"