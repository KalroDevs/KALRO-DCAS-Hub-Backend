# apps/ussd/handler.py
import json
import logging
import hashlib
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.views import View
from django.utils import timezone

logger = logging.getLogger('ussd')


class USSDSessionManager:
    """Manage USSD session state."""
    
    def __init__(self):
        self.sessions = {}
    
    def get_session(self, session_id):
        return self.sessions.get(session_id, {})
    
    def update_session(self, session_id, data):
        if session_id not in self.sessions:
            self.sessions[session_id] = {
                'created_at': timezone.now().isoformat(),
                'menu_history': []
            }
        self.sessions[session_id].update(data)
        if 'current_menu' in data:
            self.sessions[session_id]['menu_history'].append(data['current_menu'])
    
    def clear_session(self, session_id):
        if session_id in self.sessions:
            del self.sessions[session_id]


session_manager = USSDSessionManager()


@method_decorator(csrf_exempt, name='dispatch')
class USSDGatewayView(View):
    """Handle USSD requests from Africa's Talking."""
    
    MENU_MAIN = """CON Karibu KALRO
1. Hali ya Hewa
2. Ushauri wa Kilimo
3. Bei za Masoko
4. Ripoti Mashambani
5. Msaada
6. Lugha / Language
7. Toka"""
    
    MENU_WEATHER = """CON Hali ya Hewa:
1. Leo
2. Wiki Nzima
3. Msimu
4. Tahadhari
5. Rudi Nyuma"""
    
    MENU_ADVISORY = """CON Ushauri wa Kilimo:
1. Kupanda
2. Mbolea
3. Wadudu na Magonjwa
4. Palizi
5. Kuvuna
6. Mifugo
7. Rudi Nyuma"""
    
    MENU_MARKET = """CON Bei za Masoko:
1. Nafaka
2. Maharage na Njugu
3. Matunda na Mboga
4. Mifugo
5. Tafuta Bidhaa
6. Rudi Nyuma"""
    
    MENU_REPORT = """CON Ripoti:
1. Hali ya Mazao
2. Ripoti Wadudu
3. Ripoti Magonjwa
4. Piga Picha
5. Rudi Nyuma"""
    
    def post(self, request):
        """Handle incoming USSD request."""
        try:
            session_id = request.POST.get('sessionId')
            phone_number = request.POST.get('phoneNumber')
            service_code = request.POST.get('serviceCode')
            text = request.POST.get('text', '')
            
            # Log the request
            self._log_ussd_request(session_id, phone_number, text)
            
            # Parse text to get navigation path
            text_parts = text.split('*') if text else []
            
            # Get or create session
            session_data = session_manager.get_session(session_id)
            
            # Find or create farmer
            farmer = self._get_or_create_farmer(phone_number)
            
            # Process based on user input
            if not text_parts:
                response_text = self.MENU_MAIN
                session_manager.update_session(session_id, {
                    'level': 'main',
                    'current_menu': 'main',
                    'farmer_id': str(farmer.id) if farmer else None
                })
                
            elif text_parts[0] == '1':
                response_text = self._handle_weather(text_parts, phone_number, farmer)
                
            elif text_parts[0] == '2':
                response_text = self._handle_advisory(text_parts, phone_number, farmer)
                
            elif text_parts[0] == '3':
                response_text = self._handle_market(text_parts, phone_number)
                
            elif text_parts[0] == '4':
                response_text = self._handle_report(text_parts, phone_number, farmer)
                
            elif text_parts[0] == '5':
                response_text = self._handle_help(text_parts)
                
            elif text_parts[0] == '6':
                response_text = self._handle_language(text_parts, session_id)
                
            elif text_parts[0] == '7':
                response_text = "END Asante kwa kutumia KALRO. Karibu tena!"
                session_manager.clear_session(session_id)
                
            else:
                response_text = "END Chaguo batili. Tafadhali jaribu tena."
            
            # Save USSD interaction
            self._save_interaction(session_id, phone_number, farmer, text, response_text)
            
            return HttpResponse(response_text, content_type='text/plain')
            
        except Exception as e:
            logger.error(f"USSD Error: {str(e)}", exc_info=True)
            return HttpResponse("END Samahani, kuna tatizo la kiufundi. Jaribu tena baadaye.", 
                              content_type='text/plain')
    
    def _handle_weather(self, text_parts, phone_number, farmer):
        """Handle weather menu."""
        if len(text_parts) == 1:
            return self.MENU_WEATHER
        
        if text_parts[1] == '1':
            return self._get_daily_weather(farmer)
        elif text_parts[1] == '2':
            return self._get_weekly_forecast(farmer)
        elif text_parts[1] == '3':
            return self._get_seasonal_forecast(farmer)
        elif text_parts[1] == '4':
            return self._get_weather_alerts(farmer)
        elif text_parts[1] == '5':
            return self.MENU_MAIN
        
        return "END Samahani, huduma haipatikani kwa sasa."
    
    def _handle_advisory(self, text_parts, phone_number, farmer):
        """Handle advisory menu."""
        if len(text_parts) == 1:
            return self.MENU_ADVISORY
        
        if text_parts[1] == '7':
            return self.MENU_MAIN
        
        return self._get_advisory(farmer, text_parts[1] if len(text_parts) > 1 else None)
    
    def _handle_market(self, text_parts, phone_number):
        """Handle market prices."""
        if len(text_parts) == 1:
            return self.MENU_MARKET
        
        if text_parts[1] == '6':
            return self.MENU_MAIN
        
        return self._get_market_prices(text_parts[1] if len(text_parts) > 1 else None)
    
    def _handle_report(self, text_parts, phone_number, farmer):
        """Handle field reports."""
        if len(text_parts) == 1:
            return self.MENU_REPORT
        
        if text_parts[1] == '5':
            return self.MENU_MAIN
        
        if text_parts[1] == '1':
            return self._report_crop_condition(farmer)
        
        return "CON Ripoti yako imepokelewa. Asante.\n0. Rudi Nyuma"
    
    def _handle_help(self, text_parts):
        """Handle help menu."""
        return """CON Msaada wa KALRO:
1. Kuhusu Huduma
2. Jinsi ya Kujisajili
3. Wasiliana Nasi
4. Maswali Yanayoulizwa Mara kwa Mara
5. Rudi Nyuma"""
    
    def _handle_language(self, text_parts, session_id):
        """Handle language selection."""
        return """CON Chagua Lugha / Choose Language:
1. Kiswahili
2. English
3. Dholuo
4. Kikuyu
5. Kikamba
6. Rudi Nyuma / Back"""
    
    def _get_or_create_farmer(self, phone_number):
        """Find or create farmer from phone number."""
        try:
            from apps.beneficiaries.models import Farmer
            
            phone_hash = hashlib.sha256(phone_number.encode()).hexdigest()
            farmer = Farmer.objects.filter(farmer_mobile_number_hash=phone_hash).first()
            
            if not farmer:
                # Create basic registration
                farmer = Farmer.objects.create(
                    farmer_name=f"Farmer {phone_number[-4:]}",
                    farmer_mobile_number_hash=phone_hash,
                    farmer_mobile_number_encrypted=phone_number.encode(),
                    onboarding_channel='USSD',
                    preferred_channels='USSD',
                    preferred_language='sw'
                )
                logger.info(f"New farmer registered via USSD: {farmer.farmer_uuid}")
            
            return farmer
            
        except Exception as e:
            logger.error(f"Error getting/creating farmer: {str(e)}")
            return None
    
    def _get_daily_weather(self, farmer):
        """Get today's weather for farmer."""
        if not farmer or not farmer.ward:
            return "CON Tafadhali sasisha eneo lako kwanza.\n0. Rudi Nyuma"
        
        try:
            from apps.weather.models import GridWeatherData
            
            weather = GridWeatherData.objects.filter(
                grid_id=farmer.ward.code,
                weather_date=timezone.now().date()
            ).first()
            
            if weather:
                return f"""CON Hali ya Hewa Leo - {farmer.ward.name}:
Joto: {weather.avg_temperature:.1f}°C
Mvua: {weather.total_precipitation:.1f}mm
Unyevu: {weather.avg_relativeHumidity:.0f}%
Upepo: {weather.avg_wind_speed:.1f} km/h
0. Rudi Nyuma"""
            
            return "CON Hakuna data ya hewa kwa sasa.\n0. Rudi Nyuma"
            
        except Exception as e:
            logger.error(f"Weather fetch error: {str(e)}")
            return "END Samahani, hatukuweza kupata taarifa za hewa."
    
    def _get_weekly_forecast(self, farmer):
        """Get weekly forecast."""
        return "CON Utabiri wa Wiki:\nJumatatu: Jua 28°C\nJumanne: Mvua 25°C\nJumatano: Jua 27°C\nAlhamisi: Mvua 24°C\nIjumaa: Jua 28°C\n0. Rudi Nyuma"
    
    def _get_seasonal_forecast(self, farmer):
        """Get seasonal forecast."""
        return "CON Utabiri wa Msimu:\nMvua za Masika: Zinatarajiwa kuwa za wastani.\nMwezi wa Aprili - Mei\n0. Rudi Nyuma"
    
    def _get_weather_alerts(self, farmer):
        """Get active weather alerts."""
        try:
            from apps.weather.models import WeatherEvent
            
            alerts = WeatherEvent.objects.filter(
                is_active=True,
                valid_until__gt=timezone.now()
            )
            
            if farmer and farmer.ward:
                alerts = alerts.filter(affected_wards=farmer.ward)
            
            if alerts.exists():
                alert = alerts.first()
                return f"""CON TAHADHARI:
{alert.description[:150]}
0. Rudi Nyuma"""
            
            return "CON Hakuna tahadhari kwa sasa.\n0. Rudi Nyuma"
            
        except Exception as e:
            return "CON Hakuna tahadhari kwa sasa.\n0. Rudi Nyuma"
    
    def _get_advisory(self, farmer, advisory_type):
        """Get personalized advisory."""
        if not farmer:
            return "CON Tafadhali jisajili kwanza.\n0. Rudi Nyuma"
        
        try:
            from advisories.models import GeneratedAdvisory, SMSDispatchQueue
            
            dispatch = SMSDispatchQueue.objects.filter(
                farmer=farmer,
                status='SENT'
            ).select_related('final_advisory').order_by('-sent_at').first()
            
            if dispatch and dispatch.final_advisory:
                advisory = dispatch.final_advisory
                return f"""CON Ushauri:
                {advisory.message_1[:150]}
                1. Soma Zaidi
                0. Rudi Nyuma"""
            
            return "CON Hakuna ushauri mpya kwa sasa.\n0. Rudi Nyuma"
            
        except Exception as e:
            return "CON Hakuna ushauri kwa sasa.\n0. Rudi Nyuma"
    
    def _get_market_prices(self, category):
        """Get market prices."""
        prices = {
            '1': "Nafaka:\nMahindi: 3,500/=\nMchele: 12,000/=\nNgano: 5,500/=\nMtama: 4,000/=",
            '2': "Maharage na Njugu:\nMaharage: 8,000/=\nNjugu: 6,500/=\nDengu: 9,000/=\nSoya: 5,500/=",
            '3': "Matunda na Mboga:\nNyanya: 3,500/=\nVitunguu: 2,500/=\nViazi: 2,000/=\nSukuma: 1,500/=",
            '4': "Mifugo:\nNg'ombe: 45,000/=\nMbuzi: 6,500/=\nKondoo: 5,500/=\nKuku: 800/=",
        }
        price_text = prices.get(category, "Bei za soko hazipo kwa sasa.")
        return f"CON {price_text}\n0. Rudi Nyuma"
    
    def _report_crop_condition(self, farmer):
        """Handle crop condition report."""
        return "CON Hali ya Mazao:\n1. Nzuri\n2. Wastani\n3. Mbaya\n4. Rudi Nyuma"
    
    def _log_ussd_request(self, session_id, phone_number, text):
        """Log USSD request."""
        logger.info(f"USSD Request - Session: {session_id}, Phone: {phone_number[-4:]}, Text: {text}")
    
    def _save_interaction(self, session_id, phone_number, farmer, request_text, response_text):
        """Save USSD interaction to database."""
        try:
            from apps.communications.models import USSDInteraction
            
            USSDInteraction.objects.create(
                session_id=session_id,
                farmer=farmer,
                phone_number_hash=hashlib.sha256(phone_number.encode()).hexdigest(),
                phone_number_encrypted=phone_number.encode(),
                current_menu=request_text.split('*')[-1] if request_text else 'main',
                user_inputs=request_text.split('*') if request_text else [],
                session_end=timezone.now() if 'END' in response_text else None,
                session_completed='END' in response_text
            )
        except Exception as e:
            logger.error(f"Error saving USSD interaction: {str(e)}")
    
    def get(self, request):
        """Handle GET requests for testing."""
        return HttpResponse("KALRO USSD Gateway Active", content_type='text/plain')