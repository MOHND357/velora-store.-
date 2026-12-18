import os

FILES = {
'customer_app/pubspec.yaml': r'''name: velora_store
description: VELORA Store
publish_to: 'none'
version: 1.0.0+1

environment:
  sdk: '>=3.3.0 <4.0.0'

dependencies:
  flutter:
    sdk: flutter
  flutter_localizations:
    sdk: flutter
  firebase_core: ^3.6.0
  firebase_auth: ^5.3.1
  cloud_firestore: ^5.4.4
  provider: ^6.1.2
  image_picker: ^1.1.2
  shared_preferences: ^2.3.2

flutter:
  uses-material-design: true
''',

'customer_app/lib/firebase_options.dart': r'''import 'package:firebase_core/firebase_core.dart' show FirebaseOptions;

class DefaultFirebaseOptions {
  static FirebaseOptions get currentPlatform => android;

  static const FirebaseOptions android = FirebaseOptions(
    apiKey: 'AIzaSyDG8i6F9tQ-64fhCo19JUGMZJPM6Qod3B8',
    appId: '1:122192516638:android:4b064680562c8adb9e800f',
    messagingSenderId: '122192516638',
    projectId: 'velora-store-a919d',
    storageBucket: 'velora-store-a919d.firebasestorage.app',
  );
}
''',

'customer_app/lib/theme.dart': r'''import 'package:flutter/material.dart';

const kCream = Color(0xFFFBF6EC);
const kCream2 = Color(0xFFF3EAD3);
const kGold = Color(0xFFC9A227);
const kBlack = Color(0xFF1A1A1A);

ThemeData veloraTheme() => ThemeData(
  useMaterial3: true,
  scaffoldBackgroundColor: kCream,
  colorScheme: ColorScheme.fromSeed(seedColor: kGold, primary: kGold, secondary: kGold, surface: kCream, onPrimary: Colors.white, onSurface: kBlack),
  appBarTheme: const AppBarTheme(backgroundColor: kCream, foregroundColor: kBlack, elevation: 0, centerTitle: true, titleTextStyle: TextStyle(color: kBlack, fontSize: 18, fontWeight: FontWeight.bold)),
  elevatedButtonTheme: ElevatedButtonThemeData(style: ElevatedButton.styleFrom(backgroundColor: kGold, foregroundColor: Colors.white, padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 14), shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)), textStyle: const TextStyle(fontWeight: FontWeight.bold))),
  inputDecorationTheme: InputDecorationTheme(filled: true, fillColor: Colors.white, contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14), border: OutlineInputBorder(borderRadius: BorderRadius.circular(12), borderSide: BorderSide(color: kGold.withOpacity(0.3))), enabledBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(12), borderSide: BorderSide(color: kGold.withOpacity(0.3))), focusedBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(12), borderSide: const BorderSide(color: kGold, width: 1.5))),
  cardTheme: CardTheme(color: Colors.white, elevation: 0, shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14), side: BorderSide(color: kGold.withOpacity(0.15)))),
);
''',

'customer_app/lib/models.dart': r'''import 'package:cloud_firestore/cloud_firestore.dart';

class Product {
  final String id, name, description, categoryId, categoryName;
  final double price;
  final double? oldPrice;
  final List<String> sizes, colors, images;
  final int quantity, soldCount;
  final bool visible;
  Product({required this.id, required this.name, required this.description, required this.price, this.oldPrice, required this.sizes, required this.colors, required this.images, required this.quantity, required this.soldCount, required this.categoryId, required this.categoryName, required this.visible});
  factory Product.fromDoc(DocumentSnapshot doc) {
    final m = (doc.data() as Map<String, dynamic>?) ?? {};
    return Product(
      id: doc.id,
      name: m['name'] ?? '',
      description: m['description'] ?? '',
      price: (m['price'] ?? 0).toDouble(),
      oldPrice: m['oldPrice'] != null ? (m['oldPrice'] as num).toDouble() : null,
      sizes: List<String>.from(m['sizes'] ?? const []),
      colors: List<String>.from(m['colors'] ?? const []),
      images: List<String>.from(m['images'] ?? const []),
      quantity: (m['quantity'] ?? 0) as int,
      soldCount: (m['soldCount'] ?? 0) as int,
      categoryId: m['categoryId'] ?? '',
      categoryName: m['categoryName'] ?? '',
      visible: m['visible'] ?? true);
  }
  bool get hasDiscount => oldPrice != null && oldPrice! > price;
  bool get inStock => quantity > 0;
}

class Category {
  final String id, name, image;
  final int order;
  final bool visible;
  Category({required this.id, required this.name, required this.image, required this.order, required this.visible});
  factory Category.fromDoc(DocumentSnapshot doc) {
    final m = (doc.data() as Map<String, dynamic>?) ?? {};
    return Category(id: doc.id, name: m['name'] ?? '', image: m['image'] ?? '', order: (m['order'] ?? 0) as int, visible: m['visible'] ?? true);
  }
}

class BannerItem {
  final String id, image, title;
  final int order;
  final bool active;
  BannerItem({required this.id, required this.image, required this.title, required this.order, required this.active});
  factory BannerItem.fromDoc(DocumentSnapshot doc) {
    final m = (doc.data() as Map<String, dynamic>?) ?? {};
    return BannerItem(id: doc.id, image: m['image'] ?? '', title: m['title'] ?? '', order: (m['order'] ?? 0) as int, active: m['active'] ?? true);
  }
}

class PaymentMethod {
  final String id, name, accountNumber, accountHolder, image;
  final int order;
  final bool active;
  PaymentMethod({required this.id, required this.name, required this.accountNumber, required this.accountHolder, required this.image, required this.order, required this.active});
  factory PaymentMethod.fromDoc(DocumentSnapshot doc) {
    final m = (doc.data() as Map<String, dynamic>?) ?? {};
    return PaymentMethod(id: doc.id, name: m['name'] ?? '', accountNumber: m['accountNumber'] ?? '', accountHolder: m['accountHolder'] ?? '', image: m['image'] ?? '', order: (m['order'] ?? 0) as int, active: m['active'] ?? true);
  }
}

class UserProfile {
  final String name, phone, address;
  UserProfile({required this.name, required this.phone, required this.address});
  factory UserProfile.fromDoc(DocumentSnapshot doc) {
    final m = (doc.data() as Map<String, dynamic>?) ?? {};
    return UserProfile(name: m['name'] ?? '', phone: m['phone'] ?? '', address: m['address'] ?? '');
  }
}

class CartItem {
  final String productId, name, size, color, image;
  final double price;
  int quantity;
  CartItem({required this.productId, required this.name, required this.price, required this.size, required this.color, required this.quantity, required this.image});
  Map<String, dynamic> toJson() => {'productId': productId, 'name': name, 'price': price, 'size': size, 'color': color, 'quantity': quantity, 'image': image};
  factory CartItem.fromJson(Map<String, dynamic> m) => CartItem(productId: m['productId'], name: m['name'], price: (m['price'] as num).toDouble(), size: m['size'], color: m['color'], quantity: m['quantity'], image: m['image']);
}

class OrderItem {
  final String productId, name, size, color, image;
  final double price;
  final int quantity;
  OrderItem({required this.productId, required this.name, required this.price, required this.size, required this.color, required this.quantity, required this.image});
  factory OrderItem.fromMap(Map<String, dynamic> m) => OrderItem(productId: m['productId'], name: m['name'], price: (m['price'] as num).toDouble(), size: m['size'], color: m['color'], quantity: m['quantity'], image: m['image']);
  Map<String, dynamic> toMap() => {'productId': productId, 'name': name, 'price': price, 'size': size, 'color': color, 'quantity': quantity, 'image': image};
}

class Order {
  final String id, userId, customerName, phone, address, status;
  final String paymentMethodId, paymentMethodName;
  final String? paymentProofUrl, deliveryNote;
  final List<OrderItem> items;
  final double total;
  final DateTime createdAt;
  Order({required this.id, required this.userId, required this.customerName, required this.phone, required this.address, required this.status, required this.paymentMethodId, required this.paymentMethodName, this.paymentProofUrl, this.deliveryNote, required this.items, required this.total, required this.createdAt});
  factory Order.fromDoc(DocumentSnapshot doc) {
    final m = (doc.data() as Map<String, dynamic>?) ?? {};
    return Order(
      id: doc.id,
      userId: m['userId'] ?? '',
      customerName: m['customerName'] ?? '',
      phone: m['phone'] ?? '',
      address: m['address'] ?? '',
      status: m['status'] ?? 'new',
      paymentMethodId: m['paymentMethodId'] ?? '',
      paymentMethodName: m['paymentMethodName'] ?? '',
      paymentProofUrl: m['paymentProofUrl'],
      deliveryNote: m['deliveryNote'],
      items: ((m['items'] as List?) ?? const []).map((e) => OrderItem.fromMap(Map<String, dynamic>.from(e))).toList(),
      total: (m['total'] ?? 0).toDouble(),
      createdAt: (m['createdAt'] as Timestamp?)?.toDate() ?? DateTime.now());
  }
}

const orderStatusLabels = <String, String>{
  'new': 'طلب جديد',
  'payment_review': 'بانتظار مراجعة الدفع',
  'payment_confirmed': 'تم تأكيد الدفع',
  'preparing': 'قيد التجهيز',
  'shipping': 'خرج للتوصيل',
  'delivered': 'تم التسليم',
  'rejected': 'مرفوض',
  'cancelled': 'ملغي',
};
''',

'customer_app/lib/providers.dart': r'''import 'dart:convert';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'models.dart';

class CartProvider extends ChangeNotifier {
  final String userId;
  final List<CartItem> _items = [];
  CartProvider(this.userId) { _load(); }

  List<CartItem> get items => List.unmodifiable(_items);
  double get total => _items.fold(0.0, (s, e) => s + e.price * e.quantity);
  int get count => _items.fold(0, (s, e) => s + e.quantity);

  Future<void> _load() async {
    final prefs = await SharedPreferences.getInstance();
    final raw = prefs.getString('cart_$userId');
    if (raw != null && raw.isNotEmpty) {
      final list = jsonDecode(raw) as List;
      _items..clear()..addAll(list.map((e) => CartItem.fromJson(Map<String, dynamic>.from(e))));
      notifyListeners();
    }
  }

  Future<void> _save() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('cart_$userId', jsonEncode(_items.map((e) => e.toJson()).toList()));
  }

  void add(CartItem item) {
    final idx = _items.indexWhere((e) => e.productId == item.productId && e.size == item.size && e.color == item.color);
    if (idx >= 0) { _items[idx].quantity += item.quantity; } else { _items.add(item); }
    _save(); notifyListeners();
  }

  void updateQty(int idx, int q) {
    if (q <= 0) { _items.removeAt(idx); } else { _items[idx].quantity = q; }
    _save(); notifyListeners();
  }

  void remove(int idx) { _items.removeAt(idx); _save(); notifyListeners(); }
  void clear() { _items.clear(); _save(); notifyListeners(); }
}

class FavoritesProvider extends ChangeNotifier {
  final String userId;
  final Set<String> _ids = {};
  FavoritesProvider(this.userId) { _listen(); }

  Set<String> get ids => _ids;
  bool isFav(String pid) => _ids.contains(pid);

  void _listen() {
    FirebaseFirestore.instance.collection('users').doc(userId).collection('favorites').snapshots().listen((snap) {
      _ids..clear()..addAll(snap.docs.map((d) => d.id));
      notifyListeners();
    });
  }

  Future<void> toggle(String productId) async {
    final ref = FirebaseFirestore.instance.collection('users').doc(userId).collection('favorites').doc(productId);
    if (_ids.contains(productId)) { await ref.delete(); } else { await ref.set({'addedAt': FieldValue.serverTimestamp()}); }
  }
}
''',

'customer_app/lib/widgets.dart': r'''import 'dart:convert';
import 'package:flutter/material.dart';
import 'theme.dart';
import 'models.dart';

class VeloraLogo extends StatelessWidget {
  final double size;
  const VeloraLogo({super.key, this.size = 64});
  @override
  Widget build(BuildContext context) => Column(mainAxisSize: MainAxisSize.min, children: [
    Container(padding: EdgeInsets.all(size * 0.18), decoration: BoxDecoration(shape: BoxShape.circle, border: Border.all(color: kGold, width: 2)), child: Icon(Icons.shopping_bag, color: kGold, size: size)),
    SizedBox(height: size * 0.12),
    Text('VELORA', style: TextStyle(color: kBlack, fontSize: size * 0.28, fontWeight: FontWeight.w900, letterSpacing: 4)),
  ]);
}

class ImageView extends StatelessWidget {
  final String url;
  final double? width, height;
  final BoxFit fit;
  const ImageView(this.url, {super.key, this.width, this.height, this.fit = BoxFit.cover});

  Widget _placeholder() => Container(width: width, height: height, color: kCream2, child: const Icon(Icons.image_outlined, color: kGold));

  @override
  Widget build(BuildContext context) {
    if (url.isEmpty) return _placeholder();
    if (url.startsWith('data:')) {
      try {
        final b64 = url.substring(url.indexOf(',') + 1);
        return Image.memory(base64Decode(b64), width: width, height: height, fit: fit, errorBuilder: (_, __, ___) => _placeholder(), gaplessPlayback: true);
      } catch (_) { return _placeholder(); }
    }
    return Image.network(url, width: width, height: height, fit: fit,
      loadingBuilder: (_, child, progress) => progress == null ? child : Container(width: width, height: height, color: kCream2, child: const Center(child: SizedBox(width: 20, height: 20, child: CircularProgressIndicator(color: kGold, strokeWidth: 2)))),
      errorBuilder: (_, __, ___) => _placeholder());
  }
}

class NetworkImageBox extends ImageView {
  const NetworkImageBox(super.url, {super.key, super.width, super.height, super.fit});
}

class ProductCard extends StatelessWidget {
  final Product product;
  final VoidCallback onTap;
  final bool isFav;
  final VoidCallback onToggleFav;
  const ProductCard({super.key, required this.product, required this.onTap, required this.isFav, required this.onToggleFav});

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: Container(
        decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(14), border: Border.all(color: kGold.withOpacity(0.15))),
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          Expanded(child: ClipRRect(
            borderRadius: const BorderRadius.vertical(top: Radius.circular(14)),
            child: Stack(fit: StackFit.expand, children: [
              ImageView(product.images.isNotEmpty ? product.images.first : ''),
              Positioned(top: 6, left: 6, child: GestureDetector(
                onTap: onToggleFav,
                child: Container(padding: const EdgeInsets.all(6), decoration: const BoxDecoration(color: Colors.white, shape: BoxShape.circle), child: Icon(isFav ? Icons.favorite : Icons.favorite_border, color: isFav ? Colors.red : kGold, size: 20)),
              )),
              if (!product.inStock) Positioned(bottom: 0, left: 0, right: 0, child: Container(padding: const EdgeInsets.symmetric(vertical: 4), color: Colors.black87, child: const Text('نفذت الكمية', textAlign: TextAlign.center, style: TextStyle(color: Colors.white, fontSize: 11)))),
              if (product.hasDiscount) Positioned(top: 6, right: 6, child: Container(
                padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 3),
                decoration: BoxDecoration(color: kGold, borderRadius: BorderRadius.circular(6)),
                child: Text('-${((1 - product.price / product.oldPrice!) * 100).round()}%', style: const TextStyle(color: Colors.white, fontSize: 10, fontWeight: FontWeight.bold)),
              )),
            ]),
          )),
          Padding(
            padding: const EdgeInsets.all(8),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(product.name, maxLines: 1, overflow: TextOverflow.ellipsis, style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 13)),
              const SizedBox(height: 4),
              Row(children: [
                Text('${product.price.toStringAsFixed(0)} ر.س', style: const TextStyle(color: kGold, fontWeight: FontWeight.bold, fontSize: 13)),
                if (product.hasDiscount) ...[
                  const SizedBox(width: 4),
                  Text('${product.oldPrice!.toStringAsFixed(0)}', style: const TextStyle(color: Colors.grey, fontSize: 11, decoration: TextDecoration.lineThrough)),
                ],
              ]),
            ]),
          ),
        ]),
      ),
    );
  }
}
''',

'customer_app/lib/main.dart': r'''import 'package:firebase_auth/firebase_auth.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:provider/provider.dart';

import 'firebase_options.dart';
import 'theme.dart';
import 'providers.dart';
import 'screens/register_screen.dart';
import 'screens/main_shell.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Firebase.initializeApp(options: DefaultFirebaseOptions.currentPlatform);
  runApp(const VeloraApp());
}

class VeloraApp extends StatefulWidget {
  const VeloraApp({super.key});
  @override
  State<VeloraApp> createState() => _VeloraAppState();
}

class _VeloraAppState extends State<VeloraApp> {
  User? _user;
  bool _loading = true;
  bool _needsRegister = false;
  String? _error;

  @override
  void initState() { super.initState(); _init(); }

  Future<void> _init() async {
    try {
      User? user = FirebaseAuth.instance.currentUser;
      user ??= (await FirebaseAuth.instance.signInAnonymously()).user;
      final doc = await FirebaseFirestore.instance.collection('users').doc(user!.uid).get();
      if (!mounted) return;
      setState(() { _user = user; _needsRegister = !doc.exists; _loading = false; });
    } catch (e) {
      if (!mounted) return;
      setState(() { _error = 'فشل الاتصال: $e'; _loading = false; });
    }
  }

  Future<void> _signOut() async {
    await FirebaseAuth.instance.signOut();
    final cred = await FirebaseAuth.instance.signInAnonymously();
    if (!mounted) return;
    setState(() { _user = cred.user; _needsRegister = true; });
  }

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'VELORA',
      debugShowCheckedModeBanner: false,
      theme: veloraTheme(),
      locale: const Locale('ar', 'SA'),
      supportedLocales: const [Locale('ar', 'SA')],
      localizationsDelegates: const [
        GlobalMaterialLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
      ],
      builder: (context, child) => Directionality(textDirection: TextDirection.rtl, child: child!),
      home: _buildHome(),
    );
  }

  Widget _buildHome() {
    if (_loading) return const Scaffold(body: Center(child: CircularProgressIndicator()));
    if (_error != null) return Scaffold(body: Center(child: Padding(padding: const EdgeInsets.all(24), child: Text(_error!, textAlign: TextAlign.center))));
    if (_needsRegister) return RegisterScreen(userId: _user!.uid, onDone: () => setState(() => _needsRegister = false));
    return MultiProvider(
      providers: [
        ChangeNotifierProvider(create: (_) => CartProvider(_user!.uid)),
        ChangeNotifierProvider(create: (_) => FavoritesProvider(_user!.uid)),
      ],
      child: MainShell(userId: _user!.uid, onSignOut: _signOut),
    );
  }
}
''',
}

for p, c in FILES.items():
    os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(c)
print(f'✅ customer part 1: {len(FILES)} files')
