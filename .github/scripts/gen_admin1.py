import os

FILES = {
'admin_app/pubspec.yaml': r'''name: velora_admin
description: VELORA Admin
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
  image_picker: ^1.1.2
  intl: ^0.19.0

flutter:
  uses-material-design: true
''',

'admin_app/lib/firebase_options.dart': r'''import 'package:firebase_core/firebase_core.dart' show FirebaseOptions;

class DefaultFirebaseOptions {
  static FirebaseOptions get currentPlatform => android;

  static const FirebaseOptions android = FirebaseOptions(
    apiKey: 'AIzaSyDG8i6F9tQ-64fhCo19JUGMZJPM6Qod3B8',
    appId: '1:122192516638:android:53587d3ba1099b9c9e800f',
    messagingSenderId: '122192516638',
    projectId: 'velora-store-a919d',
    storageBucket: 'velora-store-a919d.firebasestorage.app',
  );
}
''',

'admin_app/lib/theme.dart': r'''import 'package:flutter/material.dart';

const kCream = Color(0xFFFBF6EC);
const kCream2 = Color(0xFFF3EAD3);
const kGold = Color(0xFFC9A227);
const kBlack = Color(0xFF1A1A1A);

ThemeData veloraTheme() => ThemeData(
  useMaterial3: true,
  scaffoldBackgroundColor: kCream,
  colorScheme: ColorScheme.fromSeed(seedColor: kGold, primary: kGold, secondary: kGold, surface: kCream, onPrimary: Colors.white, onSurface: kBlack),
  appBarTheme: const AppBarTheme(backgroundColor: kCream, foregroundColor: kBlack, elevation: 0, centerTitle: true, titleTextStyle: TextStyle(color: kBlack, fontSize: 18, fontWeight: FontWeight.bold)),
  elevatedButtonTheme: ElevatedButtonThemeData(style: ElevatedButton.styleFrom(backgroundColor: kGold, foregroundColor: Colors.white, padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 12), shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)), textStyle: const TextStyle(fontWeight: FontWeight.bold))),
  inputDecorationTheme: InputDecorationTheme(filled: true, fillColor: Colors.white, contentPadding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12), border: OutlineInputBorder(borderRadius: BorderRadius.circular(12), borderSide: BorderSide(color: kGold.withOpacity(0.3))), enabledBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(12), borderSide: BorderSide(color: kGold.withOpacity(0.3))), focusedBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(12), borderSide: const BorderSide(color: kGold, width: 1.5))),
  cardTheme: CardTheme(color: Colors.white, elevation: 0, shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14), side: BorderSide(color: kGold.withOpacity(0.15)))),
);
''',

'admin_app/lib/models.dart': r'''import 'package:cloud_firestore/cloud_firestore.dart';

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

class OrderItem {
  final String productId, name, size, color, image;
  final double price;
  final int quantity;
  OrderItem({required this.productId, required this.name, required this.price, required this.size, required this.color, required this.quantity, required this.image});
  factory OrderItem.fromMap(Map<String, dynamic> m) => OrderItem(productId: m['productId'], name: m['name'], price: (m['price'] as num).toDouble(), size: m['size'], color: m['color'], quantity: m['quantity'], image: m['image']);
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

class Customer {
  final String id, name, phone, address;
  Customer({required this.id, required this.name, required this.phone, required this.address});
  factory Customer.fromDoc(DocumentSnapshot doc) {
    final m = (doc.data() as Map<String, dynamic>?) ?? {};
    return Customer(id: doc.id, name: m['name'] ?? '', phone: m['phone'] ?? '', address: m['address'] ?? '');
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

'admin_app/lib/widgets.dart': r'''import 'dart:convert';
import 'package:flutter/material.dart';
import 'theme.dart';

class AdminImageView extends StatelessWidget {
  final String url;
  final double? width, height;
  final BoxFit fit;
  const AdminImageView(this.url, {super.key, this.width, this.height, this.fit = BoxFit.cover});

  Widget _placeholder() => Container(width: width, height: height, color: kCream2, child: const Icon(Icons.image, color: kGold));

  @override
  Widget build(BuildContext context) {
    if (url.isEmpty) return _placeholder();
    if (url.startsWith('data:')) {
      try {
        final b64 = url.substring(url.indexOf(',') + 1);
        return Image.memory(base64Decode(b64), width: width, height: height, fit: fit, errorBuilder: (_, __, ___) => _placeholder(), gaplessPlayback: true);
      } catch (_) { return _placeholder(); }
    }
    return Image.network(url, width: width, height: height, fit: fit, errorBuilder: (_, __, ___) => _placeholder());
  }
}
''',

'admin_app/lib/main.dart': r'''import 'package:firebase_auth/firebase_auth.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';

import 'firebase_options.dart';
import 'theme.dart';
import 'screens/login_screen.dart';
import 'screens/dashboard_screen.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Firebase.initializeApp(options: DefaultFirebaseOptions.currentPlatform);
  runApp(const VeloraAdminApp());
}

class VeloraAdminApp extends StatefulWidget {
  const VeloraAdminApp({super.key});
  @override
  State<VeloraAdminApp> createState() => _State();
}

class _State extends State<VeloraAdminApp> {
  bool _loading = true;
  bool _isAdmin = false;

  @override
  void initState() { super.initState(); _check(); }

  Future<void> _check() async {
    final u = FirebaseAuth.instance.currentUser;
    if (u == null) { setState(() { _loading = false; _isAdmin = false; }); return; }
    final doc = await FirebaseFirestore.instance.collection('admins').doc(u.uid).get();
    setState(() { _isAdmin = doc.exists; _loading = false; });
  }

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'VELORA ADMIN',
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
      home: _loading
          ? const Scaffold(body: Center(child: CircularProgressIndicator()))
          : _isAdmin
              ? DashboardScreen(onSignOut: () async {
                  await FirebaseAuth.instance.signOut();
                  setState(() => _isAdmin = false);
                })
              : LoginScreen(onSuccess: () => setState(() => _isAdmin = true)),
    );
  }
}
''',

'admin_app/lib/screens/login_screen.dart': r'''import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_auth/firebase_auth.dart';
import 'package:flutter/material.dart';
import '../theme.dart';

class LoginScreen extends StatefulWidget {
  final VoidCallback onSuccess;
  const LoginScreen({super.key, required this.onSuccess});
  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final _email = TextEditingController();
  final _pass = TextEditingController();
  bool _loading = false;
  String? _error;

  Future<void> _login() async {
    setState(() { _loading = true; _error = null; });
    try {
      final cred = await FirebaseAuth.instance.signInWithEmailAndPassword(email: _email.text.trim(), password: _pass.text);
      final adminDoc = await FirebaseFirestore.instance.collection('admins').doc(cred.user!.uid).get();
      if (!adminDoc.exists) {
        await FirebaseAuth.instance.signOut();
        throw Exception('ليس لديك صلاحيات مدير');
      }
      widget.onSuccess();
    } catch (e) {
      setState(() => _error = e.toString().replaceAll('Exception: ', ''));
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(child: SingleChildScrollView(padding: const EdgeInsets.all(24), child: Column(children: [
        const SizedBox(height: 60),
        Container(padding: const EdgeInsets.all(16), decoration: BoxDecoration(shape: BoxShape.circle, border: Border.all(color: kGold, width: 2)), child: const Icon(Icons.shopping_bag, color: kGold, size: 64)),
        const SizedBox(height: 12),
        const Text('VELORA ADMIN', style: TextStyle(fontSize: 22, fontWeight: FontWeight.w900, letterSpacing: 3)),
        const SizedBox(height: 40),
        TextField(controller: _email, keyboardType: TextInputType.emailAddress, decoration: const InputDecoration(labelText: 'البريد الإلكتروني', prefixIcon: Icon(Icons.email_outlined))),
        const SizedBox(height: 12),
        TextField(controller: _pass, obscureText: true, decoration: const InputDecoration(labelText: 'كلمة المرور', prefixIcon: Icon(Icons.lock_outline))),
        if (_error != null) Padding(padding: const EdgeInsets.only(top: 12), child: Text(_error!, style: const TextStyle(color: Colors.red))),
        const SizedBox(height: 24),
        SizedBox(width: double.infinity, child: ElevatedButton(
          onPressed: _loading ? null : _login,
          child: _loading
              ? const SizedBox(height: 20, width: 20, child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2))
              : const Text('تسجيل الدخول'),
        )),
        const SizedBox(height: 24),
        const Text('ملاحظة: يجب إنشاء حساب المدير من Firebase Console وإضافته في مجموعة admins بمعرف المستخدم (UID).', style: TextStyle(color: Colors.grey, fontSize: 12), textAlign: TextAlign.center),
      ]))),
    );
  }
}
''',

'admin_app/lib/screens/dashboard_screen.dart': r'''import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import '../theme.dart';
import 'products_screen.dart';
import 'categories_screen.dart';
import 'orders_screen.dart';
import 'customers_screen.dart';
import 'payment_methods_screen.dart';
import 'banners_screen.dart';
import 'notifications_screen.dart';

class DashboardScreen extends StatelessWidget {
  final Future<void> Function() onSignOut;
  const DashboardScreen({super.key, required this.onSignOut});

  @override
  Widget build(BuildContext context) {
    final fs = FirebaseFirestore.instance;
    return Scaffold(
      appBar: AppBar(
        title: const Text('لوحة التحكم'),
        actions: [
          IconButton(icon: const Icon(Icons.logout), onPressed: () async {
            final ok = await showDialog<bool>(context: context, builder: (_) => AlertDialog(
              title: const Text('تسجيل الخروج'),
              actions: [
                TextButton(onPressed: () => Navigator.pop(context, false), child: const Text('إلغاء')),
                ElevatedButton(onPressed: () => Navigator.pop(context, true), child: const Text('خروج')),
              ],
            ));
            if (ok == true) onSignOut();
          }),
        ],
      ),
      body: ListView(padding: const EdgeInsets.all(16), children: [
        StreamBuilder<QuerySnapshot>(
          stream: fs.collection('orders').snapshots(),
          builder: (context, snap) {
            final orders = snap.data?.docs ?? [];
            double totalSales = 0;
            int newOrders = 0, preparing = 0;
            for (final o in orders) {
              final m = o.data() as Map<String, dynamic>;
              final s = m['status'] as String? ?? '';
              if (s == 'payment_confirmed' || s == 'preparing' || s == 'shipping' || s == 'delivered') {
                totalSales += (m['total'] as num?)?.toDouble() ?? 0;
              }
              if (s == 'payment_review' || s == 'new') newOrders++;
              if (s == 'preparing') preparing++;
            }
            return GridView.count(
              crossAxisCount: 2, shrinkWrap: true, physics: const NeverScrollableScrollPhysics(),
              childAspectRatio: 1.6, mainAxisSpacing: 8, crossAxisSpacing: 8,
              children: [
                _stat('إجمالي المبيعات', '${totalSales.toStringAsFixed(0)} ر.س', Icons.trending_up),
                _stat('عدد الطلبات', '${orders.length}', Icons.receipt_long),
                _stat('طلبات جديدة', '$newOrders', Icons.fiber_new),
                _stat('قيد التجهيز', '$preparing', Icons.build_outlined),
              ],
            );
          },
        ),
        const SizedBox(height: 16),
        FutureBuilder<QuerySnapshot>(
          future: fs.collection('users').get(),
          builder: (context, snap) {
            final count = snap.data?.docs.length ?? 0;
            return _menuTile(context, 'العملاء', 'إجمالي: $count', Icons.people_outline, () => Navigator.push(context, MaterialPageRoute(builder: (_) => const CustomersScreen())));
          },
        ),
        FutureBuilder<QuerySnapshot>(
          future: fs.collection('products').get(),
          builder: (context, snap) {
            final list = snap.data?.docs ?? [];
            int inStock = 0, outOfStock = 0;
            for (final p in list) {
              final q = ((p.data() as Map)['quantity'] ?? 0) as int;
              if (q > 0) inStock++; else outOfStock++;
            }
            return _menuTile(context, 'المنتجات', 'متوفر: $inStock • نفد: $outOfStock', Icons.inventory_2_outlined, () => Navigator.push(context, MaterialPageRoute(builder: (_) => const ProductsScreen())));
          },
        ),
        _menuTile(context, 'الأقسام', 'إدارة أقسام المتجر', Icons.category_outlined, () => Navigator.push(context, MaterialPageRoute(builder: (_) => const CategoriesScreen()))),
        _menuTile(context, 'الطلبات', 'إدارة وتحديث الطلبات', Icons.receipt_long_outlined, () => Navigator.push(context, MaterialPageRoute(builder: (_) => const OrdersScreen()))),
        _menuTile(context, 'وسائل الدفع', 'حسابات البنوك والمحافظ', Icons.payment, () => Navigator.push(context, MaterialPageRoute(builder: (_) => const PaymentMethodsScreen()))),
        _menuTile(context, 'البنرات والعروض', 'إعلانات الصفحة الرئيسية', Icons.image_outlined, () => Navigator.push(context, MaterialPageRoute(builder: (_) => const BannersScreen()))),
        _menuTile(context, 'الإشعارات', 'إرسال إشعارات للعملاء', Icons.notifications_outlined, () => Navigator.push(context, MaterialPageRoute(builder: (_) => const NotificationsScreen()))),
      ]),
    );
  }

  Widget _stat(String title, String value, IconData icon) => Card(
    child: Padding(padding: const EdgeInsets.all(12), child: Column(mainAxisAlignment: MainAxisAlignment.center, crossAxisAlignment: CrossAxisAlignment.start, children: [
      Row(children: [
        Icon(icon, color: kGold, size: 20),
        const SizedBox(width: 6),
        Expanded(child: Text(title, style: const TextStyle(fontSize: 12, color: Colors.grey), overflow: TextOverflow.ellipsis)),
      ]),
      const SizedBox(height: 6),
      Text(value, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: kGold)),
    ])),
  );

  Widget _menuTile(BuildContext context, String title, String sub, IconData icon, VoidCallback onTap) =>
    Card(child: ListTile(
      leading: Icon(icon, color: kGold),
      title: Text(title, style: const TextStyle(fontWeight: FontWeight.bold)),
      subtitle: Text(sub, style: const TextStyle(fontSize: 12)),
      trailing: const Icon(Icons.arrow_forward_ios, size: 14),
      onTap: onTap,
    ));
}
''',
}

for p, c in FILES.items():
    os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(c)
print(f'✅ admin part 1: {len(FILES)} files')
