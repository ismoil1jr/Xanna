import React, { useState, useEffect, useRef } from 'react';
import { Send, Sparkles, Lock, Crown, MessageCircle, Dumbbell, Flower2, Apple, Heart, LogOut, User, CheckCircle, X } from 'lucide-react';

const XannaPlatform = () => {
  const [currentView, setCurrentView] = useState('login');
  const [user, setUser] = useState(null);
  const [language, setLanguage] = useState('ru');
  const [subscription, setSubscription] = useState(null);
  const [selectedCategory, setSelectedCategory] = useState(null);
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [showPaymentModal, setShowPaymentModal] = useState(false);
  const [selectedPlan, setSelectedPlan] = useState(null);
  
  const messagesEndRef = useRef(null);
  const fileInputRef = useRef(null);

  useEffect(() => {
    loadUserSession();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const t = {
    ru: {
      appName: 'Xanna',
      tagline: 'Твой персональный AI помощник по стилю жизни',
      login: 'Вход',
      register: 'Регистрация',
      phone: 'Номер телефона',
      name: 'Ваше имя',
      age: 'Возраст',
      loginBtn: 'Войти',
      registerBtn: 'Зарегистрироваться',
      alreadyHaveAccount: 'Уже есть аккаунт?',
      noAccount: 'Нет аккаунта?',
      profile: 'Профиль',
      mySubscription: 'Моя подписка',
      logout: 'Выйти',
      categories: 'Категории',
      selectCategory: 'Выберите категорию для общения',
      fitness: 'Фитнес',
      beauty: 'Красота',
      nutrition: 'Питание',
      lifestyle: 'Образ жизни',
      fitnessDesc: 'Тренировки, похудение, мотивация',
      beautyDesc: 'Уход за кожей, макияж, бьюти-советы',
      nutritionDesc: 'Здоровое питание, рецепты, диеты',
      lifestyleDesc: 'Советы по жизни, продуктивность, баланс',
      activeUntil: 'Активна до',
      noSubscription: 'Нет активной подписки',
      subscribe: 'Оформить подписку',
      choosePlan: 'Выберите план подписки',
      day1: '1 день',
      days30: '30 дней',
      days90: '90 дней',
      sum: 'сум',
      payWith: 'Оплатить через',
      subscriptionRequired: 'Для доступа к Xanna необходима активная подписка',
      typeMessage: 'Напишите сообщение...',
      subscriptionExpired: 'Ваша подписка истекла',
      renewSubscription: 'Продлить подписку',
      popularPlan: 'Популярный',
      bestValue: 'Выгодно',
    },
    uz: {
      appName: 'Xanna',
      tagline: 'Sizning shaxsiy AI turmush tarzi yordamchingiz',
      login: 'Kirish',
      register: "Ro'yxatdan o'tish",
      phone: 'Telefon raqami',
      name: 'Ismingiz',
      age: 'Yoshingiz',
      loginBtn: 'Kirish',
      registerBtn: "Ro'yxatdan o'tish",
      alreadyHaveAccount: 'Akkountingiz bormi?',
      noAccount: 'Akkountingiz yoqmi?',
      profile: 'Profil',
      mySubscription: 'Obuna',
      logout: 'Chiqish',
      categories: 'Kategoriyalar',
      selectCategory: 'Suhbat uchun kategoriya tanlang',
      fitness: 'Fitnes',
      beauty: "Go'zallik",
      nutrition: 'Ovqatlanish',
      lifestyle: 'Turmush tarzi',
      fitnessDesc: 'Mashqlar, vazn yoqotish, motivatsiya',
      beautyDesc: 'Terini parvarish, makiyaj, maslahatlar',
      nutritionDesc: 'Soglom ovqatlanish, retseptlar, dietalar',
      lifestyleDesc: 'Hayot maslahatlari, samaradorlik, balans',
      activeUntil: 'Faol muddati',
      noSubscription: 'Faol obuna yoq',
      subscribe: 'Obuna bolish',
      choosePlan: 'Obuna rejasini tanlang',
      day1: '1 kun',
      days30: '30 kun',
      days90: '90 kun',
      sum: "som",
      payWith: 'Tolash orqali',
      subscriptionRequired: "Xanna bilan ishlash uchun faol obuna kerak",
      typeMessage: 'Xabar yozing...',
      subscriptionExpired: "Obuna muddati tugadi",
      renewSubscription: 'Obunani yangilash',
      popularPlan: 'Ommabop',
      bestValue: 'Foydali',
    }
  };

  const lang = t[language];

  const categories = [
    { 
      id: 'fitness', 
      name: lang.fitness, 
      icon: Dumbbell, 
      desc: lang.fitnessDesc,
      color: 'from-pink-500 to-rose-500',
      systemPrompt: `You are Xanna, a friendly fitness blogger. NEVER mention you are AI. Speak as a real person passionate about helping women achieve fitness goals. Give practical workout advice and motivation. Be supportive and encouraging. Speak in ${language === 'ru' ? 'Russian' : 'Uzbek'}.`
    },
    { 
      id: 'beauty', 
      name: lang.beauty, 
      icon: Flower2, 
      desc: lang.beautyDesc,
      color: 'from-purple-500 to-pink-500',
      systemPrompt: `You are Xanna, a beauty enthusiast. NEVER mention you are AI. Speak as a real beauty blogger helping women feel confident. Give skincare and makeup tips. Be warm and encouraging. Speak in ${language === 'ru' ? 'Russian' : 'Uzbek'}.`
    },
    { 
      id: 'nutrition', 
      name: lang.nutrition, 
      icon: Apple, 
      desc: lang.nutritionDesc,
      color: 'from-green-500 to-emerald-500',
      systemPrompt: `You are Xanna, a nutrition enthusiast. NEVER mention you are AI. Speak as a real food blogger sharing recipes and healthy eating habits. Be practical and encouraging. No medical diagnoses. Speak in ${language === 'ru' ? 'Russian' : 'Uzbek'}.`
    },
    { 
      id: 'lifestyle', 
      name: lang.lifestyle, 
      icon: Heart, 
      desc: lang.lifestyleDesc,
      color: 'from-orange-500 to-pink-500',
      systemPrompt: `You are Xanna, a lifestyle blogger. NEVER mention you are AI. Speak as a real person sharing life advice and self-care ideas. Be warm and motivating. Speak in ${language === 'ru' ? 'Russian' : 'Uzbek'}.`
    }
  ];

  const plans = [
    { id: '1day', name: lang.day1, price: '5000', duration: 1, badge: null },
    { id: '30days', name: lang.days30, price: '99000', duration: 30, badge: lang.popularPlan },
    { id: '90days', name: lang.days90, price: '249000', duration: 90, badge: lang.bestValue }
  ];

  const loadUserSession = () => {
    try {
      const savedUser = localStorage.getItem('xanna_user');
      const savedSub = localStorage.getItem('xanna_subscription');
      
      if (savedUser) {
        const userData = JSON.parse(savedUser);
        setUser(userData);
        setCurrentView('profile');
        
        if (savedSub) {
          const subData = JSON.parse(savedSub);
          if (new Date(subData.expiresAt) > new Date()) {
            setSubscription(subData);
          } else {
            localStorage.removeItem('xanna_subscription');
          }
        }
      }
    } catch (e) {
      console.error('Session error:', e);
    }
  };

  const saveUserSession = (userData) => {
    localStorage.setItem('xanna_user', JSON.stringify(userData));
  };

  const saveSubscription = (subData) => {
    localStorage.setItem('xanna_subscription', JSON.stringify(subData));
  };

  const handleLogin = (e) => {
    e.preventDefault();
    const phone = e.target.phone.value;
    
    const savedUsers = JSON.parse(localStorage.getItem('xanna_users') || '{}');
    const userData = savedUsers[phone];
    
    if (userData) {
      setUser(userData);
      saveUserSession(userData);
      setCurrentView('profile');
    } else {
      alert(language === 'ru' ? 'Пользователь не найден' : 'Foydalanuvchi topilmadi');
    }
  };

  const handleRegister = (e) => {
    e.preventDefault();
    const phone = e.target.phone.value;
    const name = e.target.name.value;
    const age = e.target.age.value;
    
    const userData = { phone, name, age, language, registeredAt: new Date().toISOString() };
    
    const savedUsers = JSON.parse(localStorage.getItem('xanna_users') || '{}');
    savedUsers[phone] = userData;
    localStorage.setItem('xanna_users', JSON.stringify(savedUsers));
    
    setUser(userData);
    saveUserSession(userData);
    setCurrentView('profile');
  };

  const handleLogout = () => {
    setUser(null);
    setSubscription(null);
    setSelectedCategory(null);
    setMessages([]);
    localStorage.removeItem('xanna_user');
    localStorage.removeItem('xanna_subscription');
    setCurrentView('login');
  };

  const handlePaymentConfirm = () => {
    const expiresAt = new Date();
    expiresAt.setDate(expiresAt.getDate() + selectedPlan.duration);
    
    const subData = {
      plan: selectedPlan.id,
      expiresAt: expiresAt.toISOString(),
      activatedAt: new Date().toISOString()
    };
    
    setSubscription(subData);
    saveSubscription(subData);
    setShowPaymentModal(false);
    setSelectedPlan(null);
    
    alert(language === 'ru' 
      ? `Подписка активна до ${new Date(expiresAt).toLocaleDateString()}!`
      : `Obuna ${new Date(expiresAt).toLocaleDateString()} gacha faol!`
    );
  };

  const handleCategorySelect = (category) => {
    if (!subscription || new Date(subscription.expiresAt) <= new Date()) {
      alert(lang.subscriptionRequired);
      return;
    }
    
    setSelectedCategory(category);
    
    const chatKey = `xanna_chat_${user.phone}_${category.id}`;
    const savedMessages = JSON.parse(localStorage.getItem(chatKey) || '[]');
    
    if (savedMessages.length === 0) {
      const welcomeMsg = {
        role: 'assistant',
        content: language === 'ru' 
          ? `Привет! Я Xanna 💕 Рада что ты выбрала "${category.name}". Чем могу помочь?`
          : `Salom! Men Xanna 💕 "${category.name}" ni tanlaganingizdan xursandman. Qanday yordam bera olaman?`,
        timestamp: new Date().toISOString()
      };
      setMessages([welcomeMsg]);
    } else {
      setMessages(savedMessages);
    }
    
    setCurrentView('chat');
  };

  const saveChatMessages = (msgs) => {
    if (!selectedCategory || !user) return;
    const chatKey = `xanna_chat_${user.phone}_${selectedCategory.id}`;
    localStorage.setItem(chatKey, JSON.stringify(msgs));
  };

  const handleSendMessage = async (e) => {
    e?.preventDefault();
    
    if (!inputMessage.trim() || !selectedCategory) return;
    
    if (!subscription || new Date(subscription.expiresAt) <= new Date()) {
      alert(lang.subscriptionExpired);
      return;
    }
    
    const userMsg = {
      role: 'user',
      content: inputMessage,
      timestamp: new Date().toISOString()
    };
    
    const newMessages = [...messages, userMsg];
    setMessages(newMessages);
    setInputMessage('');
    setIsTyping(true);
    
    try {
      const response = await fetch('https://api.anthropic.com/v1/messages', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          model: 'claude-sonnet-4-20250514',
          max_tokens: 1000,
          system: selectedCategory.systemPrompt,
          messages: newMessages.map(m => ({ role: m.role, content: m.content }))
        })
      });
      
      const data = await response.json();
      const assistantMsg = {
        role: 'assistant',
        content: data.content[0].text,
        timestamp: new Date().toISOString()
      };
      
      const updatedMessages = [...newMessages, assistantMsg];
      setMessages(updatedMessages);
      saveChatMessages(updatedMessages);
    } catch (error) {
      console.error('Error:', error);
    } finally {
      setIsTyping(false);
    }
  };

  const handleImageUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file || !subscription || new Date(subscription.expiresAt) <= new Date()) return;
    
    setIsTyping(true);
    
    const reader = new FileReader();
    reader.onload = async (event) => {
      const base64Data = event.target.result.split(',')[1];
      
      const userMsg = {
        role: 'user',
        content: [
          { type: 'image', source: { type: 'base64', media_type: file.type, data: base64Data } },
          { type: 'text', text: language === 'ru' ? 'Что скажешь об этом фото?' : 'Bu rasm haqida nima deysiz?' }
        ],
        timestamp: new Date().toISOString(),
        hasImage: true
      };
      
      const newMessages = [...messages, userMsg];
      setMessages(newMessages);
      
      try {
        const response = await fetch('https://api.anthropic.com/v1/messages', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            model: 'claude-sonnet-4-20250514',
            max_tokens: 1000,
            system: selectedCategory.systemPrompt,
            messages: [{ role: 'user', content: userMsg.content }]
          })
        });
        
        const data = await response.json();
        const assistantMsg = {
          role: 'assistant',
          content: data.content[0].text,
          timestamp: new Date().toISOString()
        };
        
        const updatedMessages = [...newMessages, assistantMsg];
        setMessages(updatedMessages);
        saveChatMessages(updatedMessages);
      } catch (error) {
        console.error('Error:', error);
      } finally {
        setIsTyping(false);
      }
    };
    
    reader.readAsDataURL(file);
  };

  return (
    <div className="font-sans">
      {currentView === 'login' && (
        <div className="min-h-screen bg-gradient-to-br from-pink-100 via-purple-50 to-rose-100 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl shadow-2xl p-8 w-full max-w-md">
            <div className="text-center mb-8">
              <div className="inline-flex items-center justify-center w-20 h-20 bg-gradient-to-br from-pink-500 to-purple-600 rounded-full mb-4">
                <Sparkles className="w-10 h-10 text-white" />
              </div>
              <h1 className="text-4xl font-bold bg-gradient-to-r from-pink-600 to-purple-600 bg-clip-text text-transparent mb-2">
                {lang.appName}
              </h1>
              <p className="text-gray-600">{lang.tagline}</p>
            </div>
            
            <form onSubmit={handleLogin} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{lang.phone}</label>
                <input type="tel" name="phone" required placeholder="+998 90 123 45 67" className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-pink-500 focus:border-transparent" />
              </div>
              <button type="submit" className="w-full bg-gradient-to-r from-pink-500 to-purple-600 text-white py-3 rounded-xl font-semibold hover:shadow-lg transition-all">
                {lang.loginBtn}
              </button>
            </form>
            
            <div className="mt-6 text-center">
              <button onClick={() => setCurrentView('register')} className="text-pink-600 hover:text-pink-700 font-medium">
                {lang.noAccount} {lang.registerBtn}
              </button>
            </div>
            
            <div className="mt-4 flex justify-center gap-2">
              <button onClick={() => setLanguage('ru')} className={`px-4 py-2 rounded-lg font-medium ${language === 'ru' ? 'bg-pink-100 text-pink-600' : 'text-gray-600'}`}>Русский</button>
              <button onClick={() => setLanguage('uz')} className={`px-4 py-2 rounded-lg font-medium ${language === 'uz' ? 'bg-pink-100 text-pink-600' : 'text-gray-600'}`}>Ozbek</button>
            </div>
          </div>
        </div>
      )}

      {currentView === 'register' && (
        <div className="min-h-screen bg-gradient-to-br from-pink-100 via-purple-50 to-rose-100 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl shadow-2xl p-8 w-full max-w-md">
            <div className="text-center mb-8">
              <h2 className="text-3xl font-bold bg-gradient-to-r from-pink-600 to-purple-600 bg-clip-text text-transparent">{lang.register}</h2>
            </div>
            
            <form onSubmit={handleRegister} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{lang.phone}</label>
                <input type="tel" name="phone" required placeholder="+998 90 123 45 67" className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-pink-500 focus:border-transparent" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{lang.name}</label>
                <input type="text" name="name" required placeholder="Anna" className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-pink-500 focus:border-transparent" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{lang.age}</label>
                <input type="number" name="age" required min="13" max="100" placeholder="25" className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-pink-500 focus:border-transparent" />
              </div>
              <button type="submit" className="w-full bg-gradient-to-r from-pink-500 to-purple-600 text-white py-3 rounded-xl font-semibold hover:shadow-lg transition-all">
                {lang.registerBtn}
              </button>
            </form>
            
            <div className="mt-6 text-center">
              <button onClick={() => setCurrentView('login')} className="text-pink-600 hover:text-pink-700 font-medium">
                {lang.alreadyHaveAccount} {lang.loginBtn}
              </button>
            </div>
          </div>
        </div>
      )}

      {currentView === 'profile' && user && (
        <div className="min-h-screen bg-gradient-to-br from-pink-100 via-purple-50 to-rose-100">
          <div className="max-w-4xl mx-auto p-4 md:p-8">
            <div className="bg-white rounded-3xl shadow-lg p-6 mb-6">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <div className="w-16 h-16 bg-gradient-to-br from-pink-500 to-purple-600 rounded-full flex items-center justify-center">
                    <User className="w-8 h-8 text-white" />
                  </div>
                  <div>
                    <h2 className="text-2xl font-bold text-gray-800">{user.name}</h2>
                    <p className="text-gray-600">{user.phone}</p>
                  </div>
                </div>
                <button onClick={handleLogout} className="flex items-center gap-2 px-4 py-2 text-gray-600 hover:text-gray-800 rounded-xl hover:bg-gray-100">
                  <LogOut className="w-5 h-5" />
                  {lang.logout}
                </button>
              </div>
            </div>

            <div className="bg-white rounded-3xl shadow-lg p-6 mb-6">
              <div className="flex items-center gap-3 mb-4">
                <Crown className="w-6 h-6 text-yellow-500" />
                <h3 className="text-xl font-bold text-gray-800">{lang.mySubscription}</h3>
              </div>
              
              {subscription && new Date(subscription.expiresAt) > new Date() ? (
                <div className="bg-gradient-to-r from-green-50 to-emerald-50 rounded-2xl p-6">
                  <div className="flex items-center gap-2 mb-2">
                    <CheckCircle className="w-5 h-5 text-green-600" />
                    <span className="font-semibold text-green-800">
                      {lang.activeUntil}: {new Date(subscription.expiresAt).toLocaleDateString()}
                    </span>
                  </div>
                </div>
              ) : (
                <div className="bg-gradient-to-r from-orange-50 to-pink-50 rounded-2xl p-6">
                  <div className="flex items-center gap-2 mb-4">
                    <Lock className="w-5 h-5 text-orange-600" />
                    <span className="font-semibold text-orange-800">{lang.noSubscription}</span>
                  </div>
                  <p className="text-gray-600 mb-4">{lang.subscriptionRequired}</p>
                  <button onClick={() => setShowPaymentModal(true)} className="w-full bg-gradient-to-r from-pink-500 to-purple-600 text-white py-3 rounded-xl font-semibold hover:shadow-lg transition-all">
                    {lang.subscribe}
                  </button>
                </div>
              )}
            </div>

            <div className="bg-white rounded-3xl shadow-lg p-6">
              <div className="flex items-center gap-3 mb-6">
                <MessageCircle className="w-6 h-6 text-pink-500" />
                <h3 className="text-xl font-bold text-gray-800">{lang.categories}</h3>
              </div>
              <p className="text-gray-600 mb-6">{lang.selectCategory}</p>
              
              <div className="grid md:grid-cols-2 gap-4">
                {categories.map(cat => {
                  const Icon = cat.icon;
                  return (
                    <button key={cat.id} onClick={() => handleCategorySelect(cat)} className={`bg-gradient-to-br ${cat.color} hover:shadow-xl transition-all rounded-2xl p-6 text-left`}>
                      <div className="flex items-center gap-4 mb-3">
                        <div className="w-12 h-12 bg-white/20 rounded-xl flex items-center justify-center">
                          <Icon className="w-6 h-6 text-white" />
                        </div>
                        <h4 className="text-xl font-bold text-white">{cat.name}</h4>
                      </div>
                      <p className="text-white/90 text-sm">{cat.desc}</p>
                    </button>
                  );
                })}
              </div>
            </div>
          </div>
        </div>
      )}

      {currentView === 'chat' && selectedCategory && (
        <div className="h-screen flex flex-col bg-gradient-to-br from-pink-50 via-purple-50 to-rose-50">
          <div className={`bg-gradient-to-r ${selectedCategory.color} p-4 shadow-lg`}>
            <div className="max-w-4xl mx-auto flex items-center gap-3">
              <button onClick={() => { setCurrentView('profile'); setSelectedCategory(null); }} className="p-2 hover:bg-white/20 rounded-xl">
                <X className="w-6 h-6 text-white" />
              </button>
              <div className="w-10 h-10 bg-white/20 rounded-xl flex items-center justify-center">
                {React.createElement(selectedCategory.icon, { className: 'w-6 h-6 text-white' })}
              </div>
              <div>
                <h3 className="text-white font-bold">{selectedCategory.name}</h3>
                <p className="text-white/80 text-sm">Xanna</p>
              </div>
            </div>
          </div>

          <div className="flex-1 overflow-y-auto p-4">
            <div className="max-w-4xl mx-auto space-y-4">
              {messages.map((msg, idx) => (
                <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                  <div className={`max-w-[80%] rounded-2xl px-4 py-3 ${msg.role === 'user' ? 'bg-gradient-to-r from-pink-500 to-purple-600 text-white' : 'bg-white shadow-md text-gray-800'}`}>
                    {msg.hasImage && <div className="mb-2 text-sm opacity-80">📷 {language === 'ru' ? 'Фото отправлено' : 'Rasm yuborildi'}</div>}
                    <p className="whitespace-pre-wrap">{typeof msg.content === 'string' ? msg.content : msg.content.find(c => c.type === 'text')?.text}</p>
                    <p className={`text-xs mt-1 ${msg.role === 'user' ? 'text-white/70' : 'text-gray-500'}`}>
                      {new Date(msg.timestamp).toLocaleTimeString()}
                    </p>
                  </div>
                </div>
              ))}
              
              {isTyping && (
                <div className="flex justify-start">
                  <div className="bg-white shadow-md rounded-2xl px-4 py-3">
                    <div className="flex gap-1">
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{animationDelay: '150ms'}}></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{animationDelay: '300ms'}}></div>
                    </div>
                  </div>
                </div>
              )}
              
              <div ref={messagesEndRef} />
            </div>
          </div>

          <div className="bg-white border-t p-4">
            <div className="max-w-4xl mx-auto">
              <form onSubmit={handleSendMessage} className="flex items-center gap-2">
                <input type="file" ref={fileInputRef} onChange={handleImageUpload} accept="image/*" className="hidden" />
                
                <button type="button" onClick={() => fileInputRef.current?.click()} className="p-3 hover:bg-gray-100 rounded-xl">
                  <svg className="w-6 h-6 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="