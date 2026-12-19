import os, re

def patch_app(app, label):
    pub = os.path.join(app, 'pubspec.yaml')
    if os.path.exists(pub):
        c = open(pub, encoding='utf-8').read()
        if 'flutter_launcher_icons' not in c:
            if 'dev_dependencies:' in c:
                c = c.replace('dev_dependencies:', 'dev_dependencies:\n  flutter_launcher_icons: ^0.14.1', 1)
            else:
                c = c.replace('\nflutter:\n', '\ndev_dependencies:\n  flutter_launcher_icons: ^0.14.1\n\nflutter:\n', 1)
        if 'flutter_local_notifications' not in c:
            c = c.replace('  image_picker: ^1.1.2', '  image_picker: ^1.1.2\n  flutter_local_notifications: ^17.2.3', 1)
        if 'assets:' not in c and 'uses-material-design: true' in c:
            c = c.replace('uses-material-design: true', 'uses-material-design: true\n  assets:\n    - assets/icon.png\n    - assets/icon_fg.png')
        open(pub, 'w', encoding='utf-8').write(c)

    with open(os.path.join(app, 'flutter_launcher_icons.yaml'), 'w', encoding='utf-8') as f:
        f.write('flutter_launcher_icons:\n  android: true\n  ios: false\n  image_path: "assets/icon.png"\n  adaptive_icon_background: "#FBF6EC"\n  adaptive_icon_foreground: "assets/icon_fg.png"\n  min_sdk_android: 23\n')

    man = os.path.join(app, 'android/app/src/main/AndroidManifest.xml')
    if os.path.exists(man):
        c = open(man, encoding='utf-8').read()
        c = re.sub(r'android:label="[^"]*"', f'android:label="{label}"', c)
        perms = []
        for perm in ['INTERNET', 'READ_MEDIA_IMAGES', 'POST_NOTIFICATIONS']:
            if f'android.permission.{perm}' not in c:
                perms.append(f'<uses-permission android:name="android.permission.{perm}"/>')
        if perms:
            c = c.replace('<application', '\n    '.join(perms) + '\n    <application', 1)
        open(man, 'w', encoding='utf-8').write(c)

    for d in ['drawable', 'drawable-v21']:
        p = os.path.join(app, 'android/app/src/main/res', d, 'launch_background.xml')
        if os.path.exists(p):
            with open(p, 'w', encoding='utf-8') as f:
                f.write('<?xml version="1.0" encoding="utf-8"?>\n<layer-list xmlns:android="http://schemas.android.com/apk/res/android">\n    <item android:drawable="@color/splash_bg" />\n    <item>\n        <bitmap android:gravity="center" android:src="@mipmap/ic_launcher" />\n    </item>\n</layer-list>\n')

    colors = os.path.join(app, 'android/app/src/main/res/values/colors.xml')
    os.makedirs(os.path.dirname(colors), exist_ok=True)
    c = open(colors, encoding='utf-8').read() if os.path.exists(colors) else '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n</resources>\n'
    if 'splash_bg' not in c:
        c = c.replace('</resources>', '    <color name="splash_bg">#FBF6EC</color>\n</resources>')
    open(colors, 'w', encoding='utf-8').write(c)

    v31 = os.path.join(app, 'android/app/src/main/res/values-v31/styles.xml')
    os.makedirs(os.path.dirname(v31), exist_ok=True)
    with open(v31, 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <style name="LaunchTheme" parent="@android:style/Theme.Light.NoTitleBar">\n        <item name="android:windowBackground">@drawable/launch_background</item>\n        <item name="android:windowSplashScreenBackground">@color/splash_bg</item>\n    </style>\n    <style name="NormalTheme" parent="@android:style/Theme.Light.NoTitleBar">\n        <item name="android:windowBackground">?android:colorBackground</item>\n    </style>\n</resources>\n')

    # Desugaring for flutter_local_notifications
    for path in [os.path.join(app, 'android/app/build.gradle'), os.path.join(app, 'android/app/build.gradle.kts')]:
        if not os.path.exists(path): continue
        c = open(path, encoding='utf-8').read()
        if path.endswith('.kts'):
            if 'isCoreLibraryDesugaringEnabled' not in c:
                c = re.sub(r'(compileOptions\s*\{)', r'\1\n        isCoreLibraryDesugaringEnabled = true', c)
            if 'desugar_jdk_libs' not in c:
                if 'dependencies {' in c:
                    c = re.sub(r'dependencies\s*\{', 'dependencies {\n    coreLibraryDesugaring("com.android.tools:desugar_jdk_libs:2.0.4")', c, count=1)
                else:
                    c += '\ndependencies {\n    coreLibraryDesugaring("com.android.tools:desugar_jdk_libs:2.0.4")\n}\n'
        else:
            if 'coreLibraryDesugaringEnabled' not in c:
                c = re.sub(r'(compileOptions\s*\{)', r'\1\n        coreLibraryDesugaringEnabled true', c)
            if 'desugar_jdk_libs' not in c:
                if 'dependencies {' in c:
                    c = re.sub(r'dependencies\s*\{', "dependencies {\n    coreLibraryDesugaring 'com.android.tools:desugar_jdk_libs:2.0.4'", c, count=1)
                else:
                    c += "\ndependencies {\n    coreLibraryDesugaring 'com.android.tools:desugar_jdk_libs:2.0.4'\n}\n"
        open(path, 'w', encoding='utf-8').write(c)

    models = os.path.join(app, 'lib/models.dart')
    if os.path.exists(models):
        c = open(models, encoding='utf-8').read()
        if '_normList' not in c:
            helper = '\nList<String> _normList(dynamic v) {\n  if (v == null) return [];\n  if (v is List) {\n    final list = List<String>.from(v);\n    if (list.length == 1 && (list.first.contains(\',\') || list.first.contains(\'،\'))) {\n      return list.first.split(RegExp("[،,]")).map((e) => e.trim()).where((e) => e.isNotEmpty).toList();\n    }\n    return list;\n  }\n  return [];\n}\n'
            lines = c.split('\n')
            li = 0
            for i, line in enumerate(lines):
                if line.startswith('import '): li = i + 1
            lines.insert(li, helper)
            c = '\n'.join(lines)
        c = c.replace("sizes: List<String>.from(m['sizes'] ?? const []),", "sizes: _normList(m['sizes']),")
        c = c.replace("colors: List<String>.from(m['colors'] ?? const []),", "colors: _normList(m['colors']),")
        open(models, 'w', encoding='utf-8').write(c)

        new_banner = '''class BannerItem {
  final String id, image, title;
  final List<String> images;
  final int order;
  final bool active;
  BannerItem({required this.id, required this.image, required this.title, required this.images, required this.order, required this.active});
  factory BannerItem.fromDoc(DocumentSnapshot doc) {
    final m = (doc.data() as Map<String, dynamic>?) ?? {};
    final raw = List<String>.from(m['images'] ?? const []);
    final single = (m['image'] ?? '') as String;
    final all = raw.isNotEmpty ? raw : (single.isNotEmpty ? [single] : <String>[]);
    return BannerItem(id: doc.id, image: single.isNotEmpty ? single : (all.isNotEmpty ? all.first : ''), images: all, title: m['title'] ?? '', order: (m['order'] ?? 0) as int, active: m['active'] ?? true);
  }
}'''
        c = open(models, encoding='utf-8').read()
        c = re.sub(r'class BannerItem \{.*?\n\}', new_banner, c, count=1, flags=re.DOTALL)
        open(models, 'w', encoding='utf-8').write(c)

patch_app('customer_app', 'VELORA')
patch_app('admin_app', 'VELORA ADMIN')

# ===== Premium Theme (both apps) =====
premium_theme = r'''import 'package:flutter/material.dart';

const kCream  = Color(0xFFFBF6EC);
const kCream2 = Color(0xFFF3EAD3);
const kGold   = Color(0xFFC9A227);
const kGoldLt = Color(0xFFE8C55A);
const kBlack  = Color(0xFF1A1A1A);

ThemeData veloraTheme() {
  final base = ThemeData(
    useMaterial3: true,
    brightness: Brightness.light,
    scaffoldBackgroundColor: kCream,
    splashColor: kGold.withOpacity(0.10),
    highlightColor: kGold.withOpacity(0.05),
    colorScheme: ColorScheme.fromSeed(seedColor: kGold, primary: kGold, secondary: kGold, surface: kCream, onPrimary: Colors.white, onSurface: kBlack),
  );
  return base.copyWith(
    appBarTheme: const AppBarTheme(backgroundColor: kCream, foregroundColor: kBlack, elevation: 0, scrolledUnderElevation: 0, centerTitle: true, titleTextStyle: TextStyle(color: kBlack, fontSize: 18, fontWeight: FontWeight.w800, letterSpacing: 0.5)),
    elevatedButtonTheme: ElevatedButtonThemeData(style: ElevatedButton.styleFrom(backgroundColor: kGold, foregroundColor: Colors.white, elevation: 6, shadowColor: kGold.withOpacity(0.45), padding: const EdgeInsets.symmetric(horizontal: 26, vertical: 15), shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)), textStyle: const TextStyle(fontWeight: FontWeight.w800, fontSize: 15, letterSpacing: 0.3))),
    textButtonTheme: TextButtonThemeData(style: TextButton.styleFrom(foregroundColor: kGold, textStyle: const TextStyle(fontWeight: FontWeight.w700))),
    inputDecorationTheme: InputDecorationTheme(
      filled: true, fillColor: Colors.white,
      contentPadding: const EdgeInsets.symmetric(horizontal: 18, vertical: 16),
      border: OutlineInputBorder(borderRadius: BorderRadius.circular(14), borderSide: BorderSide(color: kGold.withOpacity(0.25))),
      enabledBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(14), borderSide: BorderSide(color: kGold.withOpacity(0.25))),
      focusedBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(14), borderSide: const BorderSide(color: kGold, width: 1.8)),
      errorBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(14), borderSide: const BorderSide(color: Colors.redAccent, width: 1.2)),
      hintStyle: TextStyle(color: Colors.grey.shade500, fontSize: 14),
    ),
    cardTheme: CardTheme(color: Colors.white, elevation: 0, margin: EdgeInsets.zero, shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(18), side: BorderSide(color: kGold.withOpacity(0.14)))),
    dividerTheme: DividerThemeData(color: kGold.withOpacity(0.15), thickness: 1),
    snackBarTheme: SnackBarThemeData(backgroundColor: kBlack, contentTextStyle: const TextStyle(color: Colors.white, fontWeight: FontWeight.w600), behavior: SnackBarBehavior.floating, shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12))),
  );
}
'''
for app in ['customer_app', 'admin_app']:
    with open(os.path.join(app, 'lib/theme.dart'), 'w', encoding='utf-8') as f:
        f.write(premium_theme)

# ===== Premium Widgets (customer) =====
premium_widgets = r'''import 'dart:convert';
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
  Widget _placeholder() => Container(width: width, height: height, color: kCream2, child: const Center(child: Icon(Icons.image_outlined, color: kGold, size: 32)));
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
        decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(18), border: Border.all(color: kGold.withOpacity(0.16)), boxShadow: [BoxShadow(color: kGold.withOpacity(0.08), blurRadius: 14, offset: const Offset(0, 6)), BoxShadow(color: Colors.black.withOpacity(0.03), blurRadius: 6, offset: const Offset(0, 2))]),
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          Expanded(child: ClipRRect(
            borderRadius: const BorderRadius.vertical(top: Radius.circular(18)),
            child: Stack(fit: StackFit.expand, children: [
              ImageView(product.images.isNotEmpty ? product.images.first : ''),
              Positioned(left: 0, right: 0, bottom: 0, height: 46, child: Container(decoration: BoxDecoration(gradient: LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: [Colors.transparent, Colors.black.withOpacity(0.18)])))),
              Positioned(top: 8, left: 8, child: GestureDetector(onTap: onToggleFav, child: Container(padding: const EdgeInsets.all(7), decoration: BoxDecoration(color: Colors.white, shape: BoxShape.circle, boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.10), blurRadius: 6, offset: const Offset(0, 2))]), child: Icon(isFav ? Icons.favorite : Icons.favorite_border, color: isFav ? Colors.red : kGold, size: 18)))),
              if (product.hasDiscount) Positioned(top: 8, right: 8, child: Container(padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4), decoration: BoxDecoration(gradient: const LinearGradient(colors: [kGoldLt, kGold]), borderRadius: BorderRadius.circular(8), boxShadow: [BoxShadow(color: kGold.withOpacity(0.35), blurRadius: 6, offset: const Offset(0, 2))]), child: Text('-${((1 - product.price / product.oldPrice!) * 100).round()}%', style: const TextStyle(color: Colors.white, fontSize: 10, fontWeight: FontWeight.w900, letterSpacing: 0.3)))),
              if (!product.inStock) Positioned(bottom: 0, left: 0, right: 0, child: Container(padding: const EdgeInsets.symmetric(vertical: 5), color: Colors.black.withOpacity(0.85), child: const Text('نفذت الكمية', textAlign: TextAlign.center, style: TextStyle(color: Colors.white, fontSize: 11, fontWeight: FontWeight.w700, letterSpacing: 0.3)))),
            ]),
          )),
          Padding(
            padding: const EdgeInsets.fromLTRB(10, 10, 10, 12),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(product.name, maxLines: 1, overflow: TextOverflow.ellipsis, style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 13.5, color: kBlack)),
              const SizedBox(height: 6),
              Row(children: [
                const Icon(Icons.star_rounded, color: kGold, size: 14),
                const SizedBox(width: 2),
                Text('4.8', style: TextStyle(fontSize: 11, fontWeight: FontWeight.w700, color: Colors.grey.shade700)),
                const Spacer(),
                Text('${product.price.toStringAsFixed(0)} ر.س', style: const TextStyle(color: kGold, fontWeight: FontWeight.w900, fontSize: 14)),
                if (product.hasDiscount) ...[
                  const SizedBox(width: 5),
                  Text('${product.oldPrice!.toStringAsFixed(0)}', style: const TextStyle(color: Colors.grey, fontSize: 10.5, decoration: TextDecoration.lineThrough, fontWeight: FontWeight.w600)),
                ],
              ]),
            ]),
          ),
        ]),
      ),
    );
  }
}
'''
with open('customer_app/lib/widgets.dart', 'w', encoding='utf-8') as f:
    f.write(premium_widgets)

# ===== Notifications Service =====
notif_service = r'''import 'dart:io';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter_local_notifications/flutter_local_notifications.dart';
import 'package:shared_preferences/shared_preferences.dart';

class NotificationsService {
  static final _plugin = FlutterLocalNotificationsPlugin();
  static bool _inited = false;
  static bool _listening = false;

  static Future<void> init(String userId) async {
    if (!_inited) {
      _inited = true;
      const android = AndroidInitializationSettings('@mipmap/ic_launcher');
      const ios = DarwinInitializationSettings();
      await _plugin.initialize(const InitializationSettings(android: android, iOS: ios));
      if (Platform.isAndroid) {
        final ap = _plugin.resolvePlatformSpecificImplementation<AndroidFlutterLocalNotificationsPlugin>();
        await ap?.requestNotificationsPermission();
        await ap?.createNotificationChannel(const AndroidNotificationChannel('velora_notifications', 'إشعارات فيلورا', description: 'إشعارات متجر VELORA', importance: Importance.high));
      }
    }
    if (!_listening) { _listening = true; _listen(); }
  }

  static void _listen() {
    FirebaseFirestore.instance.collection('notifications').orderBy('createdAt', descending: true).limit(20).snapshots().listen((snap) async {
      final prefs = await SharedPreferences.getInstance();
      final stored = prefs.getInt('last_notif_ts');
      if (stored == null) { await prefs.setInt('last_notif_ts', DateTime.now().millisecondsSinceEpoch); return; }
      int maxTs = stored;
      final newOnes = <QueryDocumentSnapshot>[];
      for (final doc in snap.docs) {
        final ts = ((doc.data() as Map)['createdAt'] as Timestamp?)?.millisecondsSinceEpoch ?? 0;
        if (ts > stored) newOnes.add(doc);
      }
      for (final doc in newOnes.reversed) {
        final m = doc.data() as Map;
        await _show((m['title'] ?? 'إشعار جديد').toString(), (m['body'] ?? '').toString());
        final ts = (m['createdAt'] as Timestamp?)?.millisecondsSinceEpoch ?? 0;
        if (ts > maxTs) maxTs = ts;
      }
      if (newOnes.isNotEmpty) await prefs.setInt('last_notif_ts', maxTs);
    });
  }

  static Future<void> _show(String title, String body) async {
    await _plugin.show(DateTime.now().millisecondsSinceEpoch ~/ 1000, title, body, const NotificationDetails(android: AndroidNotificationDetails('velora_notifications', 'إشعارات فيلورا', channelDescription: 'إشعارات متجر VELORA', importance: Importance.high, priority: Priority.high, icon: '@mipmap/ic_launcher')));
  }
}
'''
with open('customer_app/lib/notifications_service.dart', 'w', encoding='utf-8') as f:
    f.write(notif_service)

# ===== main.dart =====
main_dart = r'''import 'package:firebase_auth/firebase_auth.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:provider/provider.dart';

import 'firebase_options.dart';
import 'theme.dart';
import 'providers.dart';
import 'notifications_service.dart';
import 'screens/register_screen.dart';
import 'screens/main_shell.dart';
import 'screens/splash_screen.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Firebase.initializeApp(options: DefaultFirebaseOptions.currentPlatform);
  runApp(const VeloraApp());
}

enum _Phase { splash, register, main, error }

class VeloraApp extends StatefulWidget {
  const VeloraApp({super.key});
  @override
  State<VeloraApp> createState() => _VeloraAppState();
}

class _VeloraAppState extends State<VeloraApp> {
  _Phase _phase = _Phase.splash;
  User? _user;
  bool _needsRegister = false;
  String? _error;

  @override
  void initState() { super.initState(); _bootstrap(); }

  Future<void> _bootstrap() async {
    final start = DateTime.now();
    try {
      User? user = FirebaseAuth.instance.currentUser;
      user ??= (await FirebaseAuth.instance.signInAnonymously()).user;
      final fs = FirebaseFirestore.instance;
      final userDoc = await fs.collection('users').doc(user!.uid).get();
      try {
        await Future.wait([
          fs.collection('categories').limit(50).get(),
          fs.collection('products').limit(50).get(),
          fs.collection('banners').limit(10).get(),
          fs.collection('payment_methods').limit(20).get(),
        ]).timeout(const Duration(seconds: 2));
      } catch (_) {}
      final elapsed = DateTime.now().difference(start).inMilliseconds;
      if (elapsed < 500) await Future.delayed(Duration(milliseconds: 500 - elapsed));
      if (!mounted) return;
      setState(() { _user = user; _needsRegister = !userDoc.exists; _phase = _needsRegister ? _Phase.register : _Phase.main; });
      if (!_needsRegister) NotificationsService.init(user.uid);
    } catch (e) {
      if (!mounted) return;
      setState(() { _error = 'فشل الاتصال: $e'; _phase = _Phase.error; });
    }
  }

  Future<void> _signOut() async {
    await FirebaseAuth.instance.signOut();
    final cred = await FirebaseAuth.instance.signInAnonymously();
    if (!mounted) return;
    setState(() { _user = cred.user; _needsRegister = true; _phase = _Phase.register; });
  }

  void _onRegistered() {
    if (!mounted) return;
    setState(() { _needsRegister = false; _phase = _Phase.main; });
    if (_user != null) NotificationsService.init(_user!.uid);
  }

  Widget _wrap({required Widget home}) => MaterialApp(
    title: 'VELORA', debugShowCheckedModeBanner: false, theme: veloraTheme(),
    locale: const Locale('ar', 'SA'), supportedLocales: const [Locale('ar', 'SA')],
    localizationsDelegates: const [GlobalMaterialLocalizations.delegate, GlobalWidgetsLocalizations.delegate, GlobalCupertinoLocalizations.delegate],
    builder: (context, child) => Directionality(textDirection: TextDirection.rtl, child: child!),
    home: home,
  );

  @override
  Widget build(BuildContext context) {
    switch (_phase) {
      case _Phase.splash: return _wrap(home: const SplashScreen());
      case _Phase.error: return _wrap(home: Scaffold(backgroundColor: kCream, body: Center(child: Padding(padding: const EdgeInsets.all(24), child: Column(mainAxisSize: MainAxisSize.min, children: [
        const Icon(Icons.wifi_off, size: 64, color: kGold), const SizedBox(height: 16),
        Text(_error ?? 'حدث خطأ', textAlign: TextAlign.center), const SizedBox(height: 20),
        ElevatedButton(onPressed: () { setState(() { _phase = _Phase.splash; _error = null; }); _bootstrap(); }, child: const Text('إعادة المحاولة')),
      ])))));
      case _Phase.register: return _wrap(home: RegisterScreen(userId: _user!.uid, onDone: _onRegistered));
      case _Phase.main: return MultiProvider(
        providers: [
          ChangeNotifierProvider(create: (_) => CartProvider(_user!.uid)),
          ChangeNotifierProvider(create: (_) => FavoritesProvider(_user!.uid)),
        ],
        child: _wrap(home: MainShell(userId: _user!.uid, onSignOut: _signOut)),
      );
      default: return _wrap(home: const Scaffold(body: Center(child: CircularProgressIndicator())));
    }
  }
}
'''
with open('customer_app/lib/main.dart', 'w', encoding='utf-8') as f:
    f.write(main_dart)

# ===== Splash =====
splash_dart = r'''import 'package:flutter/material.dart';
import '../theme.dart';

const _kBrown = Color(0xFF8B6F2A);

class SplashScreen extends StatelessWidget {
  const SplashScreen({super.key});
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: kCream,
      body: SafeArea(child: LayoutBuilder(builder: (context, constraints) => SingleChildScrollView(
        physics: const NeverScrollableScrollPhysics(),
        child: ConstrainedBox(constraints: BoxConstraints(minHeight: constraints.maxHeight),
          child: IntrinsicHeight(child: Column(children: [
            const SizedBox(height: 28),
            Image.asset('assets/icon.png', width: 140, height: 140, errorBuilder: (_, __, ___) => const SizedBox(width: 140, height: 140)),
            const SizedBox(height: 2),
            const Text('VELORA', style: TextStyle(fontFamily: 'serif', fontSize: 40, fontWeight: FontWeight.w700, letterSpacing: 7, color: _kBrown, height: 1.05)),
            const SizedBox(height: 10),
            Row(children: [
              Expanded(child: Container(height: 1.2, color: _kBrown)),
              Padding(padding: const EdgeInsets.symmetric(horizontal: 14), child: Text('فيلورا', style: TextStyle(fontFamily: 'serif', fontSize: 26, fontWeight: FontWeight.w700, color: _kBrown))),
              Expanded(child: Container(height: 1.2, color: _kBrown)),
            ]),
            const Spacer(),
            const Padding(padding: EdgeInsets.symmetric(horizontal: 24), child: Text('مرحباً بكم في\nمتجر فيلورا', textAlign: TextAlign.center, style: TextStyle(fontSize: 30, height: 1.35, fontWeight: FontWeight.w700, color: _kBrown))),
            const SizedBox(height: 34),
            const Text('جاري التحميل...', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600, color: Color(0xFF6B5A2E))),
            const Spacer(),
            const _SplashBags(),
          ])),
        ),
      ))),
    );
  }
}

class _SplashBags extends StatelessWidget {
  const _SplashBags();
  @override
  Widget build(BuildContext context) {
    return SizedBox(height: 175, child: LayoutBuilder(builder: (context, constraints) {
      final w = constraints.maxWidth;
      return Stack(clipBehavior: Clip.none, children: [
        Positioned(left: -15, bottom: 0, child: _bag(color: const Color(0xFFFBF6EC), width: w * 0.22, height: 95, ribbonColor: const Color(0xFFF5E6C8))),
        Positioned(left: w * 0.12, bottom: 0, child: _bag(color: const Color(0xFFF5E6C8), width: w * 0.28, height: 130, ribbonColor: const Color(0xFFFFF3D6))),
        Positioned(left: w * 0.33, bottom: 0, child: _bag(color: kGold, width: w * 0.32, height: 160, isMain: true)),
        Positioned(right: w * 0.14, bottom: 0, child: _bag(color: const Color(0xFF1A1A1A), width: w * 0.26, height: 115, ribbonColor: const Color(0xFFE8C55A))),
        Positioned(right: -12, bottom: 0, child: _bag(color: const Color(0xFFE8C55A), width: w * 0.18, height: 90, ribbonColor: const Color(0xFFFBF6EC))),
      ]);
    }));
  }
  Widget _bag({required Color color, required double width, required double height, Color? ribbonColor, bool isMain = false}) {
    return SizedBox(width: width, height: height, child: Stack(clipBehavior: Clip.none, alignment: Alignment.bottomCenter, children: [
      if (isMain) Positioned(top: 0, child: Container(width: width * 0.42, height: height * 0.32, decoration: BoxDecoration(border: Border.all(color: color, width: 3.5), borderRadius: BorderRadius.vertical(top: Radius.circular(width * 0.21))))),
      if (ribbonColor != null) Positioned(top: height * 0.20, child: Container(width: width * 0.55, height: 14, decoration: BoxDecoration(color: ribbonColor, borderRadius: BorderRadius.circular(7), boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.12), blurRadius: 4, offset: const Offset(0, 2))]))),
      Positioned(bottom: 0, left: 0, right: 0, top: isMain ? height * 0.25 : height * 0.30, child: Container(decoration: BoxDecoration(gradient: LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: isMain ? [const Color(0xFFD4AE3D), const Color(0xFFB08A1C)] : [color, color.withOpacity(0.88)]), borderRadius: const BorderRadius.vertical(top: Radius.circular(10)), boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.15), blurRadius: 8, offset: const Offset(0, 4))]))),
    ]));
  }
}
'''
with open('customer_app/lib/screens/splash_screen.dart', 'w', encoding='utf-8') as f:
    f.write(splash_dart)

# ===== Register =====
register_dart = r'''import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import '../theme.dart';

const _kBrown = Color(0xFF8B6F2A);

class RegisterScreen extends StatefulWidget {
  final String userId;
  final VoidCallback onDone;
  const RegisterScreen({super.key, required this.userId, required this.onDone});
  @override
  State<RegisterScreen> createState() => _RegisterScreenState();
}

class _RegisterScreenState extends State<RegisterScreen> {
  final _formKey = GlobalKey<FormState>();
  final _name = TextEditingController();
  final _phone = TextEditingController();
  final _address = TextEditingController();
  bool _loading = false;

  Future<void> _submit() async {
    if (!_formKey.currentState!.validate()) return;
    setState(() => _loading = true);
    try {
      await FirebaseFirestore.instance.collection('users').doc(widget.userId).set({
        'name': _name.text.trim(), 'phone': _phone.text.trim(), 'address': _address.text.trim(), 'createdAt': FieldValue.serverTimestamp(),
      });
      widget.onDone();
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('فشل الحفظ: $e'), backgroundColor: Colors.red));
    } finally { if (mounted) setState(() => _loading = false); }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: kCream,
      body: SafeArea(child: LayoutBuilder(builder: (context, constraints) => SingleChildScrollView(child: ConstrainedBox(
        constraints: BoxConstraints(minHeight: constraints.maxHeight),
        child: Column(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
          Padding(padding: const EdgeInsets.symmetric(horizontal: 24), child: Column(children: [
            const SizedBox(height: 16),
            Image.asset('assets/icon.png', width: 150, height: 150, errorBuilder: (_, __, ___) => const SizedBox(width: 150, height: 150)),
            const SizedBox(height: 4),
            const Text('VELORA', style: TextStyle(fontFamily: 'serif', fontSize: 40, fontWeight: FontWeight.w700, letterSpacing: 7, color: _kBrown, height: 1.05)),
            const SizedBox(height: 12),
            Row(children: [
              Expanded(child: Container(height: 1.2, color: _kBrown)),
              Padding(padding: const EdgeInsets.symmetric(horizontal: 14), child: Text('فيلورا', style: TextStyle(fontFamily: 'serif', fontSize: 26, fontWeight: FontWeight.w700, color: _kBrown))),
              Expanded(child: Container(height: 1.2, color: _kBrown)),
            ]),
            const SizedBox(height: 26),
            const Text('مرحباً بك في متجر فيلورا', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w800, color: kBlack)),
            const SizedBox(height: 8),
            Text('سجل الآن للبدء بالتسوق', style: TextStyle(fontSize: 14, color: Colors.grey.shade700, fontWeight: FontWeight.w500)),
            const SizedBox(height: 30),
            Form(key: _formKey, child: Column(children: [
              _field(_name, 'الاسم الكامل', Icons.person, validator: (v) => (v == null || v.trim().split(' ').length < 4) ? 'أدخل الاسم الكامل (رباعي)' : null),
              const SizedBox(height: 14),
              _field(_phone, 'رقم الهاتف', Icons.phone, keyboardType: TextInputType.phone, validator: (v) => (v == null || v.trim().length < 8) ? 'رقم الهاتف غير صحيح' : null),
              const SizedBox(height: 14),
              _field(_address, 'عنوان السكن', Icons.home, validator: (v) => (v == null || v.trim().isEmpty) ? 'أدخل العنوان' : null),
              const SizedBox(height: 22),
              SizedBox(width: double.infinity, height: 52, child: ElevatedButton(
                onPressed: _loading ? null : _submit,
                child: _loading ? const SizedBox(height: 22, width: 22, child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2)) : const Text('إنشاء حساب', style: TextStyle(fontSize: 17, fontWeight: FontWeight.w700)),
              )),
            ])),
          ])),
          const SizedBox(height: 16),
          const _ShoppingBagsDecoration(),
        ]),
      )))),
    );
  }

  Widget _field(TextEditingController c, String hint, IconData icon, {TextInputType? keyboardType, String? Function(String?)? validator}) {
    return TextFormField(
      controller: c, keyboardType: keyboardType, validator: validator,
      style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w600, color: kBlack),
      decoration: InputDecoration(
        hintText: hint,
        hintStyle: TextStyle(fontSize: 15, fontWeight: FontWeight.w600, color: Colors.grey.shade600),
        filled: true, fillColor: Colors.white,
        prefixIcon: Icon(icon, color: kBlack, size: 22),
        contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 16),
        border: OutlineInputBorder(borderRadius: BorderRadius.circular(12), borderSide: BorderSide(color: Colors.grey.shade300)),
        enabledBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(12), borderSide: BorderSide(color: Colors.grey.shade300)),
        focusedBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(12), borderSide: const BorderSide(color: kGold, width: 1.5)),
      ),
    );
  }
}

class _ShoppingBagsDecoration extends StatelessWidget {
  const _ShoppingBagsDecoration();
  @override
  Widget build(BuildContext context) {
    return SizedBox(height: 170, child: LayoutBuilder(builder: (context, constraints) {
      final w = constraints.maxWidth;
      return Stack(clipBehavior: Clip.none, children: [
        Positioned(left: -15, bottom: 0, child: _bag(color: const Color(0xFFFBF6EC), width: w * 0.22, height: 95, ribbonColor: const Color(0xFFF5E6C8))),
        Positioned(left: w * 0.12, bottom: 0, child: _bag(color: const Color(0xFFF5E6C8), width: w * 0.28, height: 130, ribbonColor: const Color(0xFFFFF3D6))),
        Positioned(left: w * 0.33, bottom: 0, child: _bag(color: kGold, width: w * 0.32, height: 155, isMain: true)),
        Positioned(right: w * 0.14, bottom: 0, child: _bag(color: const Color(0xFF1A1A1A), width: w * 0.26, height: 115, ribbonColor: const Color(0xFFE8C55A))),
        Positioned(right: -12, bottom: 0, child: _bag(color: const Color(0xFFE8C55A), width: w * 0.18, height: 90, ribbonColor: const Color(0xFFFBF6EC))),
      ]);
    }));
  }
  Widget _bag({required Color color, required double width, required double height, Color? ribbonColor, bool isMain = false}) {
    return SizedBox(width: width, height: height, child: Stack(clipBehavior: Clip.none, alignment: Alignment.bottomCenter, children: [
      if (isMain) Positioned(top: 0, child: Container(width: width * 0.42, height: height * 0.32, decoration: BoxDecoration(border: Border.all(color: color, width: 3.5), borderRadius: BorderRadius.vertical(top: Radius.circular(width * 0.21))))),
      if (ribbonColor != null) Positioned(top: height * 0.20, child: Container(width: width * 0.55, height: 14, decoration: BoxDecoration(color: ribbonColor, borderRadius: BorderRadius.circular(7), boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.12), blurRadius: 4, offset: const Offset(0, 2))]))),
      Positioned(bottom: 0, left: 0, right: 0, top: isMain ? height * 0.25 : height * 0.30, child: Container(decoration: BoxDecoration(gradient: LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: isMain ? [const Color(0xFFD4AE3D), const Color(0xFFB08A1C)] : [color, color.withOpacity(0.88)]), borderRadius: const BorderRadius.vertical(top: Radius.circular(10)), boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.15), blurRadius: 8, offset: const Offset(0, 4))]))),
    ]));
  }
}
'''
with open('customer_app/lib/screens/register_screen.dart', 'w', encoding='utf-8') as f:
    f.write(register_dart)

# ===== Notifications (customer - stylish cards) =====
customer_notif = r'''import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import '../theme.dart';
import '../widgets.dart';
import 'search_screen.dart';

const _kBrown = Color(0xFF8B6F2A);

class CustomerNotificationsScreen extends StatelessWidget {
  final String userId;
  const CustomerNotificationsScreen({super.key, this.userId = ''});
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: kCream,
      appBar: AppBar(backgroundColor: kCream, centerTitle: true, title: const Text('الإشعارات', style: TextStyle(fontWeight: FontWeight.w900, fontSize: 22, color: kBlack)), actions: const [Padding(padding: EdgeInsets.only(left: 12), child: Icon(Icons.notifications, color: kBlack, size: 26))]),
      body: StreamBuilder<QuerySnapshot>(
        stream: FirebaseFirestore.instance.collection('notifications').orderBy('createdAt', descending: true).snapshots(),
        builder: (context, snap) {
          if (!snap.hasData) return const Center(child: CircularProgressIndicator(color: kGold));
          final docs = snap.data!.docs;
          if (docs.isEmpty) return Center(child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [Icon(Icons.notifications_none, size: 70, color: Colors.grey.shade400), const SizedBox(height: 12), const Text('لا توجد إشعارات حالياً', style: TextStyle(color: Colors.grey, fontSize: 15))]));
          return ListView.separated(
            padding: const EdgeInsets.all(14), itemCount: docs.length,
            separatorBuilder: (_, __) => const SizedBox(height: 10),
            itemBuilder: (_, i) {
              final m = docs[i].data() as Map<String, dynamic>;
              final img = (m['image'] ?? '') as String;
              final title = (m['title'] ?? 'إشعار').toString();
              final body = (m['body'] ?? '').toString();
              final ts = (m['createdAt'] as Timestamp?)?.toDate();
              return GestureDetector(
                onTap: () { if (userId.isNotEmpty) Navigator.push(context, MaterialPageRoute(builder: (_) => SearchScreen(userId: userId))); },
                child: Container(
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(16), border: Border.all(color: kGold.withOpacity(0.15)), boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.04), blurRadius: 8, offset: const Offset(0, 2))]),
                  child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    ClipRRect(borderRadius: BorderRadius.circular(12), child: img.isNotEmpty ? ImageView(img, width: 80, height: 80, fit: BoxFit.cover) : Container(width: 80, height: 80, color: kCream2, child: const Icon(Icons.notifications, color: kGold, size: 36))),
                    const SizedBox(width: 12),
                    Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                      Text(title, style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w900, color: kBlack)),
                      const SizedBox(height: 6),
                      Text(body, style: TextStyle(fontSize: 13, color: Colors.grey.shade800, height: 1.4, fontWeight: FontWeight.w500)),
                      const SizedBox(height: 8),
                      Row(children: [
                        Expanded(child: Text(_timeAgo(ts), style: TextStyle(fontSize: 11, color: Colors.grey.shade600, fontWeight: FontWeight.w600))),
                        if (userId.isNotEmpty) const Text('تسوق الآن', style: TextStyle(fontSize: 12, fontWeight: FontWeight.w900, color: _kBrown)),
                      ]),
                    ])),
                  ]),
                ),
              );
            },
          );
        },
      ),
    );
  }

  String _timeAgo(DateTime? date) {
    if (date == null) return '';
    final diff = DateTime.now().difference(date);
    if (diff.inSeconds < 60) return 'منذ لحظات';
    if (diff.inMinutes < 60) { final m = diff.inMinutes; return 'منذ $m ${_w(m, "دقيقة", "دقيقتين", "دقائق")}'; }
    if (diff.inHours < 24) { final h = diff.inHours; return 'منذ $h ${_w(h, "ساعة", "ساعتين", "ساعات")}'; }
    if (diff.inDays < 30) { final d = diff.inDays; return 'منذ $d ${_w(d, "يوم", "يومين", "أيام")}'; }
    return '${date.year}/${date.month}/${date.day}';
  }
  String _w(int n, String s, String d, String p) { if (n == 1) return s; if (n == 2) return d; if (n >= 3 && n <= 10) return p; return s; }
}
'''
with open('customer_app/lib/screens/notifications_screen.dart', 'w', encoding='utf-8') as f:
    f.write(customer_notif)

# ===== All Categories =====
all_cats_dart = r'''import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import '../models.dart';
import '../theme.dart';
import '../widgets.dart';
import 'category_screen.dart';

class AllCategoriesScreen extends StatelessWidget {
  final String userId;
  const AllCategoriesScreen({super.key, required this.userId});
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: kCream,
      appBar: AppBar(title: const Text('كل الأقسام')),
      body: StreamBuilder<QuerySnapshot>(
        stream: FirebaseFirestore.instance.collection('categories').snapshots(),
        builder: (context, snap) {
          if (!snap.hasData) return const Center(child: CircularProgressIndicator(color: kGold));
          final cats = snap.data!.docs.map((d) => Category.fromDoc(d)).where((c) => c.visible).toList()..sort((a, b) => a.order.compareTo(b.order));
          if (cats.isEmpty) return const Center(child: Text('لا توجد أقسام'));
          return GridView.builder(
            padding: const EdgeInsets.all(12),
            gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(crossAxisCount: 3, mainAxisSpacing: 10, crossAxisSpacing: 10, childAspectRatio: 0.82),
            itemCount: cats.length,
            itemBuilder: (_, i) => GestureDetector(
              onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => CategoryScreen(category: cats[i], userId: userId))),
              child: Container(
                decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(14), border: Border.all(color: kGold.withOpacity(0.18))),
                child: Column(children: [
                  Expanded(child: ClipRRect(borderRadius: const BorderRadius.vertical(top: Radius.circular(14)), child: SizedBox.expand(child: ImageView(cats[i].image, fit: BoxFit.cover)))),
                  Padding(padding: const EdgeInsets.symmetric(vertical: 6, horizontal: 4), child: Text(cats[i].name, textAlign: TextAlign.center, maxLines: 1, overflow: TextOverflow.ellipsis, style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 12))),
                ]),
              ),
            ),
          );
        },
      ),
    );
  }
}
'''
with open('customer_app/lib/screens/all_categories_screen.dart', 'w', encoding='utf-8') as f:
    f.write(all_cats_dart)

# ===== Category =====
category_dart = r'''import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../models.dart';
import '../providers.dart';
import '../theme.dart';
import '../widgets.dart';
import 'product_detail_screen.dart';

class CategoryScreen extends StatelessWidget {
  final Category category;
  final String userId;
  const CategoryScreen({super.key, required this.category, required this.userId});

  @override
  Widget build(BuildContext context) {
    final fav = context.watch<FavoritesProvider>();
    return Scaffold(
      backgroundColor: kCream,
      appBar: AppBar(title: Text(category.name, style: const TextStyle(fontWeight: FontWeight.bold))),
      body: StreamBuilder<QuerySnapshot>(
        stream: FirebaseFirestore.instance.collection('products').snapshots(),
        builder: (context, snap) {
          if (!snap.hasData) return const Center(child: CircularProgressIndicator(color: kGold));
          final products = snap.data!.docs.map((d) => Product.fromDoc(d)).where((p) => p.visible && p.categoryId == category.id).toList();
          if (products.isEmpty) return Center(child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [Icon(Icons.inventory_2_outlined, size: 70, color: Colors.grey.shade400), const SizedBox(height: 12), const Text('لا توجد منتجات في هذا القسم حالياً', style: TextStyle(color: Colors.grey, fontSize: 15))]));
          return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Padding(padding: const EdgeInsets.fromLTRB(16, 8, 16, 8), child: Text('${products.length} منتج متوفر', style: const TextStyle(color: Colors.grey, fontSize: 13, fontWeight: FontWeight.w600))),
            Expanded(child: GridView.builder(
              padding: const EdgeInsets.symmetric(horizontal: 12),
              gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(crossAxisCount: 2, mainAxisSpacing: 12, crossAxisSpacing: 12, childAspectRatio: 0.68),
              itemCount: products.length,
              itemBuilder: (_, i) => ProductCard(
                product: products[i],
                isFav: fav.isFav(products[i].id),
                onToggleFav: () => fav.toggle(products[i].id),
                onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => ProductDetailScreen(product: products[i], userId: userId))),
              ),
            )),
          ]);
        },
      ),
    );
  }
}
'''
with open('customer_app/lib/screens/category_screen.dart', 'w', encoding='utf-8') as f:
    f.write(category_dart)

# ===== Product Detail =====
product_detail_dart = r'''import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../models.dart';
import '../providers.dart';
import '../theme.dart';
import '../widgets.dart';

class ProductDetailScreen extends StatefulWidget {
  final Product product;
  final String userId;
  const ProductDetailScreen({super.key, required this.product, required this.userId});
  @override
  State<ProductDetailScreen> createState() => _ProductDetailScreenState();
}

class _ProductDetailScreenState extends State<ProductDetailScreen> {
  String? _selectedSize;
  String? _selectedColor;
  int _qty = 1;
  int _imgIdx = 0;

  @override
  Widget build(BuildContext context) {
    final p = widget.product;
    final fav = context.watch<FavoritesProvider>();
    final images = p.images.isNotEmpty ? p.images : [''];

    return Scaffold(
      backgroundColor: kCream,
      body: SafeArea(child: ListView(padding: const EdgeInsets.only(bottom: 24), children: [
        SizedBox(height: 360, child: Stack(children: [
          PageView.builder(itemCount: images.length, onPageChanged: (i) => setState(() => _imgIdx = i), itemBuilder: (_, i) => ImageView(images[i], width: double.infinity, height: 360, fit: BoxFit.cover)),
          Positioned(top: 10, left: 10, child: GestureDetector(onTap: () => Navigator.pop(context), child: Container(padding: const EdgeInsets.all(8), decoration: BoxDecoration(color: Colors.white.withOpacity(0.9), shape: BoxShape.circle, boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.1), blurRadius: 6)]), child: const Icon(Icons.arrow_back, color: kBlack, size: 22)))),
          Positioned(top: 10, right: 10, child: GestureDetector(onTap: () => fav.toggle(p.id), child: Container(padding: const EdgeInsets.all(8), decoration: BoxDecoration(color: Colors.white.withOpacity(0.9), shape: BoxShape.circle, boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.1), blurRadius: 6)]), child: Icon(fav.isFav(p.id) ? Icons.favorite : Icons.favorite_border, color: fav.isFav(p.id) ? Colors.red : kBlack, size: 22)))),
          if (images.length > 1) Positioned(bottom: 12, left: 0, right: 0, child: Row(mainAxisAlignment: MainAxisAlignment.center, children: List.generate(images.length, (i) => Container(margin: const EdgeInsets.symmetric(horizontal: 3), width: i == _imgIdx ? 18 : 7, height: 7, decoration: BoxDecoration(color: i == _imgIdx ? kGold : Colors.white, borderRadius: BorderRadius.circular(4), boxShadow: [BoxShadow(color: Colors.black26, blurRadius: 2)]))))),
        ])),
        Padding(
          padding: const EdgeInsets.fromLTRB(20, 16, 20, 0),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(p.name, style: const TextStyle(fontSize: 24, fontWeight: FontWeight.w900, color: kBlack)),
            const SizedBox(height: 10),
            Row(children: [
              const Icon(Icons.star, color: kGold, size: 20),
              const SizedBox(width: 4),
              Text('(${120 + p.soldCount} تقييم)', style: TextStyle(color: Colors.grey.shade600, fontSize: 13, fontWeight: FontWeight.w600)),
              const Spacer(),
              Text('${p.price.toStringAsFixed(0)} ر.س', style: const TextStyle(color: kGold, fontSize: 22, fontWeight: FontWeight.w900)),
              if (p.hasDiscount) ...[const SizedBox(width: 8), Text('${p.oldPrice!.toStringAsFixed(0)} ر.س', style: const TextStyle(color: Colors.grey, fontSize: 14, decoration: TextDecoration.lineThrough))],
            ]),
            const SizedBox(height: 14),
            if (p.description.isNotEmpty) Text(p.description, style: TextStyle(fontSize: 15, color: Colors.grey.shade800, height: 1.5, fontWeight: FontWeight.w500)),
            const SizedBox(height: 20),
            if (p.sizes.isNotEmpty) ...[
              const Text('المقاس', style: TextStyle(fontSize: 15, fontWeight: FontWeight.w800, color: kBlack)),
              const SizedBox(height: 8),
              Wrap(spacing: 8, runSpacing: 8, children: p.sizes.map((s) => GestureDetector(onTap: () => setState(() => _selectedSize = s), child: Container(padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 10), decoration: BoxDecoration(color: _selectedSize == s ? kGold : Colors.white, borderRadius: BorderRadius.circular(10), border: Border.all(color: _selectedSize == s ? kGold : Colors.grey.shade300)), child: Text(s, style: TextStyle(color: _selectedSize == s ? Colors.white : kBlack, fontWeight: FontWeight.bold))))).toList()),
              const SizedBox(height: 16),
            ],
            if (p.colors.isNotEmpty) ...[
              const Text('اللون', style: TextStyle(fontSize: 15, fontWeight: FontWeight.w800, color: kBlack)),
              const SizedBox(height: 8),
              Wrap(spacing: 8, runSpacing: 8, children: p.colors.map((c) => GestureDetector(onTap: () => setState(() => _selectedColor = c), child: Container(padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 10), decoration: BoxDecoration(color: _selectedColor == c ? kGold : Colors.white, borderRadius: BorderRadius.circular(10), border: Border.all(color: _selectedColor == c ? kGold : Colors.grey.shade300)), child: Text(c, style: TextStyle(color: _selectedColor == c ? Colors.white : kBlack, fontWeight: FontWeight.bold))))).toList()),
              const SizedBox(height: 16),
            ],
            Center(child: Container(width: 200, height: 50, decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(14), border: Border.all(color: Colors.grey.shade300)), child: Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
              IconButton(icon: const Icon(Icons.remove, color: kBlack), onPressed: _qty > 1 ? () => setState(() => _qty--) : null),
              Text('$_qty', style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w900, color: kBlack)),
              IconButton(icon: const Icon(Icons.add, color: kBlack), onPressed: _qty < p.quantity ? () => setState(() => _qty++) : null),
            ]))),
            const SizedBox(height: 18),
            SizedBox(width: double.infinity, height: 54, child: ElevatedButton.icon(
              icon: const Icon(Icons.add_shopping_cart, color: Colors.white),
              label: Text(p.inStock ? 'أضف للسلة' : 'نفذت الكمية', style: const TextStyle(fontSize: 17, fontWeight: FontWeight.w800)),
              onPressed: p.inStock ? () => _addToCart(context) : null,
            )),
            const SizedBox(height: 24),
            const Text('معلومات المنتج', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w900, color: kBlack)),
            const SizedBox(height: 12),
            _infoRow(p.inStock ? 'متوفر في المخزون (${p.quantity} قطعة)' : 'نفذت الكمية', inStock: p.inStock),
            _infoRow('جودة عالية وتصميم عصري وأنيق'),
            _infoRow('إمكانية الاستبدال والاسترجاع خلال 3 أيام'),
          ]),
        ),
      ])),
    );
  }

  Widget _infoRow(String text, {bool inStock = true}) => Padding(padding: const EdgeInsets.only(bottom: 10), child: Row(children: [
    Icon(inStock ? Icons.check_circle : Icons.cancel, color: inStock ? kGold : Colors.red, size: 22),
    const SizedBox(width: 10),
    Expanded(child: Text(text, style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w600, color: kBlack))),
  ]));

  void _addToCart(BuildContext context) {
    if (widget.product.sizes.isNotEmpty && _selectedSize == null) { ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('الرجاء اختيار المقاس أولاً'))); return; }
    if (widget.product.colors.isNotEmpty && _selectedColor == null) { ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('الرجاء اختيار اللون أولاً'))); return; }
    context.read<CartProvider>().add(CartItem(productId: widget.product.id, name: widget.product.name, price: widget.product.price, size: _selectedSize ?? '', color: _selectedColor ?? '', quantity: _qty, image: widget.product.images.isNotEmpty ? widget.product.images.first : ''));
    ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('تم الإضافة إلى السلة بنجاح'), backgroundColor: kGold));
    Navigator.pop(context);
  }
}
'''
with open('customer_app/lib/screens/product_detail_screen.dart', 'w', encoding='utf-8') as f:
    f.write(product_detail_dart)

# ===== Checkout (with copy buttons + bank logo) =====
checkout_dart = r'''import 'dart:convert';
import 'dart:io';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:image_picker/image_picker.dart';
import 'package:provider/provider.dart';
import '../models.dart';
import '../providers.dart';
import '../theme.dart';
import '../widgets.dart';

const _kBrown = Color(0xFF8B6F2A);

class CheckoutScreen extends StatefulWidget {
  final String userId;
  const CheckoutScreen({super.key, required this.userId});
  @override
  State<CheckoutScreen> createState() => _CheckoutScreenState();
}

class _CheckoutScreenState extends State<CheckoutScreen> {
  UserProfile? _user;
  PaymentMethod? _method;
  String? _proofB64;
  bool _loading = true;
  bool _submitting = false;

  @override
  void initState() { super.initState(); _load(); }

  Future<void> _load() async {
    final doc = await FirebaseFirestore.instance.collection('users').doc(widget.userId).get();
    if (mounted) setState(() { _user = doc.exists ? UserProfile.fromDoc(doc) : null; _loading = false; });
  }

  Future<void> _pickProof() async {
    final x = await ImagePicker().pickImage(source: ImageSource.gallery, imageQuality: 40, maxWidth: 600);
    if (x != null) {
      final bytes = await File(x.path).readAsBytes();
      setState(() => _proofB64 = 'data:image/jpeg;base64,${base64Encode(bytes)}');
    }
  }

  Future<void> _copy(String value, String label) async {
    await Clipboard.setData(ClipboardData(text: value));
    if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('تم نسخ $label ✓'), backgroundColor: kGold, duration: const Duration(seconds: 1)));
  }

  Future<void> _submit() async {
    final cart = context.read<CartProvider>();
    if (cart.items.isEmpty) return;
    if (_user == null) { ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('بيانات الحساب ناقصة'))); return; }
    if (_method == null) { ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('اختر وسيلة دفع'))); return; }
    if (_proofB64 == null) { ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('ارفع صورة إثبات الدفع'))); return; }
    setState(() => _submitting = true);
    final fs = FirebaseFirestore.instance;
    try {
      final orderRef = fs.collection('orders').doc();
      await fs.runTransaction((tx) async {
        final refs = cart.items.map((e) => fs.collection('products').doc(e.productId)).toList();
        final snaps = <DocumentSnapshot>[];
        for (final r in refs) { snaps.add(await tx.get(r)); }
        for (int i = 0; i < cart.items.length; i++) {
          final d = snaps[i].data() as Map<String, dynamic>?;
          if (d == null) throw Exception('منتج محذوف: ${cart.items[i].name}');
          final avail = (d['quantity'] ?? 0) as int;
          if (avail < cart.items[i].quantity) throw Exception('الكمية غير كافية: ${cart.items[i].name} (متوفر $avail)');
        }
        for (int i = 0; i < cart.items.length; i++) {
          tx.update(refs[i], {'quantity': FieldValue.increment(-cart.items[i].quantity), 'soldCount': FieldValue.increment(cart.items[i].quantity)});
        }
        tx.set(orderRef, {
          'userId': widget.userId, 'customerName': _user!.name, 'phone': _user!.phone, 'address': _user!.address,
          'items': cart.items.map((e) => OrderItem(productId: e.productId, name: e.name, price: e.price, size: e.size, color: e.color, quantity: e.quantity, image: e.image).toMap()).toList(),
          'total': cart.total, 'status': 'payment_review', 'paymentMethodId': _method!.id, 'paymentMethodName': _method!.name,
          'paymentProofUrl': _proofB64, 'createdAt': FieldValue.serverTimestamp(), 'updatedAt': FieldValue.serverTimestamp(),
        });
      });
      cart.clear();
      if (!mounted) return;
      await showDialog(context: context, builder: (_) => AlertDialog(title: const Text('تم إرسال الطلب ✓'), content: const Text('سيتم مراجعة الدفع وتأكيد الطلب قريباً.'), actions: [TextButton(onPressed: () => Navigator.pop(context), child: const Text('حسناً'))]));
      if (mounted) Navigator.pop(context);
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('فشل: $e'), backgroundColor: Colors.red));
    } finally { if (mounted) setState(() => _submitting = false); }
  }

  @override
  Widget build(BuildContext context) {
    final cart = context.watch<CartProvider>();
    return Scaffold(
      backgroundColor: kCream,
      appBar: AppBar(title: const Text('الدفع وإتمام الطلب')),
      body: _loading ? const Center(child: CircularProgressIndicator(color: kGold)) : ListView(padding: const EdgeInsets.all(16), children: [
        _sectionTitle('بيانات العميل'),
        Card(child: Padding(padding: const EdgeInsets.all(14), child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          _infoRow(Icons.person, 'الاسم', _user?.name ?? '-'),
          const SizedBox(height: 8),
          _infoRow(Icons.phone, 'الهاتف', _user?.phone ?? '-'),
          const SizedBox(height: 8),
          _infoRow(Icons.location_on, 'العنوان', _user?.address ?? '-'),
        ]))),
        const SizedBox(height: 20),
        _sectionTitle('اختر وسيلة الدفع'),
        StreamBuilder<QuerySnapshot>(
          stream: FirebaseFirestore.instance.collection('payment_methods').snapshots(),
          builder: (context, snap) {
            if (!snap.hasData) return const Center(child: Padding(padding: EdgeInsets.all(20), child: CircularProgressIndicator(color: kGold)));
            final list = snap.data!.docs.map((d) => PaymentMethod.fromDoc(d)).where((m) => m.active).toList()..sort((a, b) => a.order.compareTo(b.order));
            if (list.isEmpty) return Card(child: Padding(padding: const EdgeInsets.all(20), child: Column(children: [Icon(Icons.payment, size: 48, color: Colors.grey.shade400), const SizedBox(height: 8), const Text('لا توجد وسائل دفع متاحة حالياً', style: TextStyle(color: Colors.grey))])));
            return Column(children: list.map((m) {
              final selected = _method?.id == m.id;
              return Padding(padding: const EdgeInsets.only(bottom: 10), child: GestureDetector(
                onTap: () => setState(() => _method = m),
                child: Container(
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(14), border: Border.all(color: selected ? kGold : Colors.grey.shade300, width: selected ? 2 : 1), boxShadow: selected ? [BoxShadow(color: kGold.withOpacity(0.15), blurRadius: 8, offset: const Offset(0, 2))] : null),
                  child: Row(children: [
                    Container(width: 55, height: 55, decoration: BoxDecoration(borderRadius: BorderRadius.circular(10), color: kCream2), child: ClipRRect(borderRadius: BorderRadius.circular(10), child: m.image.isNotEmpty ? ImageView(m.image, width: 55, height: 55, fit: BoxFit.cover) : const Icon(Icons.account_balance, color: kGold, size: 30))),
                    const SizedBox(width: 12),
                    Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                      Text(m.name, style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 15, color: kBlack)),
                      const SizedBox(height: 4),
                      Text(m.accountNumber, style: TextStyle(color: Colors.grey.shade700, fontSize: 13, fontWeight: FontWeight.w600)),
                      Text(m.accountHolder, style: TextStyle(color: Colors.grey.shade500, fontSize: 12)),
                    ])),
                    Container(width: 26, height: 26, decoration: BoxDecoration(shape: BoxShape.circle, color: selected ? kGold : Colors.transparent, border: Border.all(color: selected ? kGold : Colors.grey.shade400, width: 2)), child: selected ? const Icon(Icons.check, color: Colors.white, size: 18) : null),
                  ]),
                ),
              ));
            }).toList());
          },
        ),
        if (_method != null) ...[
          const SizedBox(height: 8),
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(gradient: LinearGradient(colors: [kGold.withOpacity(0.15), const Color(0xFFF3EAD3)]), borderRadius: BorderRadius.circular(14), border: Border.all(color: kGold.withOpacity(0.4))),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Row(children: const [Icon(Icons.info_outline, color: kGold, size: 22), SizedBox(width: 8), Text('تعليمات الدفع', style: TextStyle(fontWeight: FontWeight.w900, fontSize: 15, color: _kBrown))]),
              const SizedBox(height: 12),
              Text('حوّل مبلغ ${cart.total.toStringAsFixed(0)} ر.س إلى:', style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w600)),
              const SizedBox(height: 12),
              _copyRow('اسم الوسيلة', _method!.name, copyable: false),
              const SizedBox(height: 8),
              _copyRow('رقم الحساب', _method!.accountNumber),
              const SizedBox(height: 8),
              _copyRow('اسم المستفيد', _method!.accountHolder),
              const SizedBox(height: 12),
              Row(children: [Icon(Icons.warning_amber_rounded, color: Colors.orange.shade700, size: 18), const SizedBox(width: 6), Expanded(child: Text('بعد التحويل، ارفع صورة الإثبات أدناه.', style: TextStyle(fontSize: 12, color: Colors.orange.shade900)))]),
            ]),
          ),
        ],
        const SizedBox(height: 20),
        _sectionTitle('صورة إثبات التحويل'),
        const SizedBox(height: 8),
        InkWell(onTap: _pickProof, child: Container(height: 160, decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(14), border: Border.all(color: _proofB64 == null ? kGold.withOpacity(0.4) : Colors.green, width: _proofB64 == null ? 1 : 2)), child: _proofB64 == null
          ? Center(child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [Icon(Icons.cloud_upload_outlined, color: kGold, size: 44), const SizedBox(height: 8), const Text('اضغط لرفع صورة التحويل', style: TextStyle(fontWeight: FontWeight.bold, color: kBlack)), const SizedBox(height: 4), Text('من معرض الصور', style: TextStyle(color: Colors.grey.shade600, fontSize: 12))]))
          : Stack(children: [
              ClipRRect(borderRadius: BorderRadius.circular(14), child: ImageView(_proofB64!, width: double.infinity, height: 160, fit: BoxFit.cover)),
              Positioned(top: 8, right: 8, child: Container(padding: const EdgeInsets.all(6), decoration: const BoxDecoration(color: Colors.green, shape: BoxShape.circle), child: const Icon(Icons.check, color: Colors.white, size: 16))),
              Positioned(bottom: 8, left: 8, child: Container(padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5), decoration: BoxDecoration(color: Colors.black.withOpacity(0.7), borderRadius: BorderRadius.circular(20)), child: const Text('إعادة الرفع', style: TextStyle(color: Colors.white, fontSize: 11, fontWeight: FontWeight.bold)))),
            ])),
        const SizedBox(height: 24),
        SizedBox(width: double.infinity, height: 56, child: ElevatedButton(
          onPressed: _submitting ? null : _submit,
          child: _submitting ? const SizedBox(height: 22, width: 22, child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2)) : Row(mainAxisAlignment: MainAxisAlignment.center, children: [const Icon(Icons.send, color: Colors.white), const SizedBox(width: 8), Text('تأكيد وإرسال الطلب (${cart.total.toStringAsFixed(0)} ر.س)', style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w800))]),
        )),
      ])),
    );
  }

  Widget _sectionTitle(String t) => Padding(padding: const EdgeInsets.only(bottom: 8), child: Text(t, style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w900, color: kBlack)));

  Widget _infoRow(IconData icon, String label, String value) => Row(children: [Icon(icon, color: kGold, size: 18), const SizedBox(width: 8), Text('$label: ', style: TextStyle(color: Colors.grey.shade600, fontSize: 13)), Expanded(child: Text(value, style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 13)))]);

  Widget _copyRow(String label, String value, {bool copyable = true}) {
    return Container(padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10), decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(10)), child: Row(children: [
      Text('$label: ', style: TextStyle(color: Colors.grey.shade600, fontSize: 13)),
      Expanded(child: Text(value, style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 14, color: kBlack))),
      if (copyable) GestureDetector(onTap: () => _copy(value, label), child: Container(padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4), decoration: BoxDecoration(color: kGold, borderRadius: BorderRadius.circular(8)), child: const Row(mainAxisSize: MainAxisSize.min, children: [Icon(Icons.copy, color: Colors.white, size: 14), SizedBox(width: 4), Text('نسخ', style: TextStyle(color: Colors.white, fontSize: 11, fontWeight: FontWeight.bold))]))),
    ]));
  }
}
'''
with open('customer_app/lib/screens/checkout_screen.dart', 'w', encoding='utf-8') as f:
    f.write(checkout_dart)

# ===== Home (with auto-carousel multi-banner) =====
home_dart = r'''import 'dart:async';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../theme.dart';
import '../widgets.dart';
import '../models.dart';
import '../providers.dart';
import 'category_screen.dart';
import 'product_detail_screen.dart';
import 'search_screen.dart';
import 'notifications_screen.dart';
import 'all_categories_screen.dart';

const _kBrown = Color(0xFF8B6F2A);
const _kSoftGold = Color(0xFFF3D98B);

class HomeScreen extends StatelessWidget {
  final String userId;
  const HomeScreen({super.key, required this.userId});

  @override
  Widget build(BuildContext context) {
    final fav = context.watch<FavoritesProvider>();
    return Scaffold(
      backgroundColor: kCream,
      body: SafeArea(child: RefreshIndicator(
        onRefresh: () async => Future.delayed(const Duration(milliseconds: 500)),
        child: ListView(padding: const EdgeInsets.only(bottom: 24), children: [
          _topBar(context),
          _searchBar(context),
          _HomeBannerCarousel(userId: userId),
          _sectionHeader(context, 'الأقسام الرئيسية', showAll: true),
          _categoriesGrid(context),
          _sectionHeader(context, 'منتجات جديدة'),
          _productsGrid(context, fav, newest: true),
          _sectionHeader(context, 'الأكثر مبيعاً'),
          _productsGrid(context, fav, bestSeller: true),
          _sectionHeader(context, 'عروض وتخفيضات'),
          _productsGrid(context, fav, discounted: true),
        ]),
      )),
    );
  }

  Widget _topBar(BuildContext context) => Padding(padding: const EdgeInsets.fromLTRB(8, 8, 8, 4), child: Row(children: [
    IconButton(icon: const Icon(Icons.menu, size: 28, color: kBlack), onPressed: () {}),
    Expanded(child: Column(children: [
      const Text('VELORA', style: TextStyle(fontFamily: 'serif', fontSize: 26, fontWeight: FontWeight.w800, letterSpacing: 4, color: _kBrown)),
      const SizedBox(height: 2),
      Row(mainAxisAlignment: MainAxisAlignment.center, children: [Container(width: 28, height: 1, color: _kBrown), const Padding(padding: EdgeInsets.symmetric(horizontal: 6), child: Text('فيلورا', style: TextStyle(fontFamily: 'serif', fontSize: 14, fontWeight: FontWeight.bold, color: _kBrown))), Container(width: 28, height: 1, color: _kBrown)]),
    ])),
    StreamBuilder<QuerySnapshot>(
      stream: FirebaseFirestore.instance.collection('notifications').limit(9).snapshots(),
      builder: (context, snap) {
        final count = snap.data?.docs.length ?? 0;
        return Stack(clipBehavior: Clip.none, children: [
          IconButton(icon: const Icon(Icons.notifications_none, size: 28, color: kBlack), onPressed: () => Navigator.push(context, MaterialPageRoute(builder: (_) => CustomerNotificationsScreen(userId: userId)))),
          if (count > 0) Positioned(right: 6, top: 6, child: Container(padding: const EdgeInsets.all(3), decoration: const BoxDecoration(color: Colors.red, shape: BoxShape.circle), child: Text('$count', style: const TextStyle(color: Colors.white, fontSize: 9, fontWeight: FontWeight.bold)))),
        ]);
      },
    ),
  ]));

  Widget _searchBar(BuildContext context) => GestureDetector(
    onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => SearchScreen(userId: userId))),
    child: Container(margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 8), padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12), decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(24), border: Border.all(color: Colors.grey.shade300), boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.04), blurRadius: 6, offset: const Offset(0, 2))]), child: Row(children: [
      Expanded(child: Text('ابحث عن منتج...', style: TextStyle(color: Colors.grey.shade600, fontSize: 14), textAlign: TextAlign.right)),
      Icon(Icons.search, color: Colors.grey.shade600),
    ])),
  );

  Widget _sectionHeader(BuildContext context, String title, {bool showAll = false}) => Padding(padding: const EdgeInsets.fromLTRB(16, 16, 16, 8), child: Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
    Text(title, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w900, color: kBlack)),
    if (showAll) GestureDetector(onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => AllCategoriesScreen(userId: userId))), child: const Text('عرض الكل ←', style: TextStyle(color: _kBrown, fontWeight: FontWeight.bold, fontSize: 13))),
  ]));

  Widget _categoriesGrid(BuildContext context) => StreamBuilder<QuerySnapshot>(
    stream: FirebaseFirestore.instance.collection('categories').snapshots(),
    builder: (context, snap) {
      if (!snap.hasData) return const SizedBox(height: 120);
      final cats = snap.data!.docs.map((d) => Category.fromDoc(d)).where((c) => c.visible).toList()..sort((a, b) => a.order.compareTo(b.order));
      if (cats.isEmpty) return const Padding(padding: EdgeInsets.all(16), child: Text('لا توجد أقسام بعد', style: TextStyle(color: Colors.grey)));
      return GridView.builder(
        shrinkWrap: true, physics: const NeverScrollableScrollPhysics(), padding: const EdgeInsets.symmetric(horizontal: 16),
        gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(crossAxisCount: 3, mainAxisSpacing: 10, crossAxisSpacing: 10, childAspectRatio: 0.82),
        itemCount: cats.length,
        itemBuilder: (_, i) => GestureDetector(
          onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => CategoryScreen(category: cats[i], userId: userId))),
          child: Container(decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(14), border: Border.all(color: kGold.withOpacity(0.18)), boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.04), blurRadius: 6, offset: const Offset(0, 2))]), child: Column(children: [
            Expanded(child: ClipRRect(borderRadius: const BorderRadius.vertical(top: Radius.circular(14)), child: SizedBox.expand(child: ImageView(cats[i].image, fit: BoxFit.cover)))),
            Padding(padding: const EdgeInsets.symmetric(vertical: 6, horizontal: 4), child: Text(cats[i].name, textAlign: TextAlign.center, maxLines: 1, overflow: TextOverflow.ellipsis, style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 12, color: kBlack))),
          ])),
        ),
      );
    },
  );

  Widget _productsGrid(BuildContext context, FavoritesProvider fav, {bool newest = false, bool bestSeller = false, bool discounted = false}) {
    return StreamBuilder<QuerySnapshot>(
      stream: FirebaseFirestore.instance.collection('products').snapshots(),
      builder: (context, snap) {
        if (!snap.hasData) return const Padding(padding: EdgeInsets.all(24), child: Center(child: CircularProgressIndicator(color: kGold)));
        var products = snap.data!.docs.map((d) => Product.fromDoc(d)).where((p) => p.visible).toList();
        if (discounted) products = products.where((p) => p.hasDiscount).toList();
        if (bestSeller) { products.sort((a, b) => b.soldCount.compareTo(a.soldCount)); } else if (newest) { products.sort((a, b) => b.id.compareTo(a.id)); }
        products = products.take(12).toList();
        if (products.isEmpty) return const Padding(padding: EdgeInsets.all(16), child: Text('لا توجد منتجات', style: TextStyle(color: Colors.grey)));
        return GridView.builder(
          shrinkWrap: true, physics: const NeverScrollableScrollPhysics(), padding: const EdgeInsets.symmetric(horizontal: 16),
          gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(crossAxisCount: 2, mainAxisSpacing: 12, crossAxisSpacing: 12, childAspectRatio: 0.68),
          itemCount: products.length,
          itemBuilder: (_, i) => ProductCard(product: products[i], isFav: fav.isFav(products[i].id), onToggleFav: () => fav.toggle(products[i].id), onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => ProductDetailScreen(product: products[i], userId: userId)))),
        );
      },
    );
  }
}

class _HomeBannerCarousel extends StatefulWidget {
  final String userId;
  const _HomeBannerCarousel({required this.userId});
  @override
  State<_HomeBannerCarousel> createState() => _HomeBannerCarouselState();
}

class _HomeBannerCarouselState extends State<_HomeBannerCarousel> {
  final PageController _pc = PageController(viewportFraction: 0.92);
  Timer? _timer;
  int _current = 0, _count = 0, _prevCount = 0;

  void _startAuto() {
    _timer?.cancel();
    if (_count <= 1) { _timer = null; return; }
    _timer = Timer.periodic(const Duration(seconds: 4), (_) {
      if (!mounted || _count <= 1 || !_pc.hasClients) return;
      _pc.animateToPage((_current + 1) % _count, duration: const Duration(milliseconds: 500), curve: Curves.easeInOut);
    });
  }

  @override
  void dispose() { _timer?.cancel(); _pc.dispose(); super.dispose(); }

  @override
  Widget build(BuildContext context) {
    return StreamBuilder<QuerySnapshot>(
      stream: FirebaseFirestore.instance.collection('banners').snapshots(),
      builder: (context, snap) {
        if (!snap.hasData) return const SizedBox(height: 200);
        final banners = snap.data!.docs.map((d) => BannerItem.fromDoc(d)).where((b) => b.active).toList()..sort((a, b) => a.order.compareTo(b.order));
        final items = <_BannerSlide>[];
        for (final b in banners) { for (final img in b.images) { items.add(_BannerSlide(image: img, title: b.title)); } }
        if (items.isEmpty) return _buildDefault();
        _count = items.length;
        if (_current >= _count) _current = 0;
        if (_count != _prevCount) { _prevCount = _count; WidgetsBinding.instance.addPostFrameCallback((_) => _startAuto()); }
        return Column(children: [
          SizedBox(height: 200, child: PageView.builder(
            controller: _pc, padEnds: false, itemCount: _count, onPageChanged: (i) => setState(() => _current = i),
            itemBuilder: (_, i) => Padding(padding: const EdgeInsets.symmetric(horizontal: 8), child: _bannerCard(context, items[i])),
          )),
          if (_count > 1) Padding(padding: const EdgeInsets.only(top: 8), child: Row(mainAxisAlignment: MainAxisAlignment.center, children: List.generate(_count, (i) => AnimatedContainer(duration: const Duration(milliseconds: 250), margin: const EdgeInsets.symmetric(horizontal: 3), width: i == _current ? 18 : 6, height: 6, decoration: BoxDecoration(color: i == _current ? kGold : Colors.grey.shade300, borderRadius: BorderRadius.circular(3)))))),
        ]);
      },
    );
  }

  Widget _bannerCard(BuildContext context, _BannerSlide item) {
    final parts = item.title.split('|');
    final line1 = parts.isNotEmpty && parts[0].trim().isNotEmpty ? parts[0].trim() : 'اكتشف أناقتك';
    final line2 = parts.length > 1 && parts[1].trim().isNotEmpty ? parts[1].trim() : 'مع فيلورا';
    return GestureDetector(
      onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => SearchScreen(userId: widget.userId))),
      child: ClipRRect(borderRadius: BorderRadius.circular(18), child: Stack(fit: StackFit.expand, children: [
        ImageView(item.image),
        Container(decoration: BoxDecoration(gradient: LinearGradient(begin: Alignment.centerLeft, end: Alignment.centerRight, colors: [Colors.transparent, Colors.black.withOpacity(0.55)]))),
        Positioned(right: 16, top: 0, bottom: 0, child: Column(mainAxisAlignment: MainAxisAlignment.center, crossAxisAlignment: CrossAxisAlignment.end, children: [
          Text(line1, style: const TextStyle(color: Colors.white, fontSize: 20, fontWeight: FontWeight.w900, shadows: [Shadow(color: Colors.black54, blurRadius: 6)])),
          Text(line2, style: const TextStyle(color: _kSoftGold, fontSize: 20, fontWeight: FontWeight.w900, shadows: [Shadow(color: Colors.black54, blurRadius: 6)])),
          const SizedBox(height: 10),
          Container(padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 6), decoration: BoxDecoration(color: _kSoftGold, borderRadius: BorderRadius.circular(20)), child: const Text('تسوق الان', style: TextStyle(color: Colors.black, fontWeight: FontWeight.bold, fontSize: 12))),
        ])),
      ])),
    );
  }

  Widget _buildDefault() => Container(
    height: 200, margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
    decoration: BoxDecoration(borderRadius: BorderRadius.circular(18), gradient: const LinearGradient(colors: [Color(0xFFD4AE3D), Color(0xFF8B6F2A)])),
    child: Stack(fit: StackFit.expand, children: [
      Padding(padding: const EdgeInsets.all(18), child: Column(mainAxisAlignment: MainAxisAlignment.center, crossAxisAlignment: CrossAxisAlignment.end, children: [
        const Text('اكتشف أناقتك', style: TextStyle(color: Colors.white, fontSize: 22, fontWeight: FontWeight.w900)),
        const Text('مع فيلورا', style: TextStyle(color: _kSoftGold, fontSize: 22, fontWeight: FontWeight.w900)),
        const SizedBox(height: 12),
        Container(padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8), decoration: BoxDecoration(color: _kSoftGold, borderRadius: BorderRadius.circular(20)), child: const Text('تسوق الان', style: TextStyle(color: Colors.black, fontWeight: FontWeight.bold, fontSize: 13))),
      ])),
      const Positioned(left: 12, bottom: 12, child: Icon(Icons.shopping_bag, color: Colors.white54, size: 90)),
    ]),
  );
}

class _BannerSlide {
  final String image, title;
  _BannerSlide({required this.image, required this.title});
}
'''
with open('customer_app/lib/screens/home_screen.dart', 'w', encoding='utf-8') as f:
    f.write(home_dart)

# ===== MainShell =====
main_shell_dart = r'''import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../theme.dart';
import '../providers.dart';
import 'home_screen.dart';
import 'favorites_screen.dart';
import 'cart_screen.dart';
import 'orders_screen.dart';
import 'settings_screen.dart';

class MainShell extends StatefulWidget {
  final String userId;
  final Future<void> Function() onSignOut;
  const MainShell({super.key, required this.userId, required this.onSignOut});
  @override
  State<MainShell> createState() => _MainShellState();
}

class _MainShellState extends State<MainShell> {
  int _index = 0;
  @override
  Widget build(BuildContext context) {
    final cart = context.watch<CartProvider>();
    final screens = [
      HomeScreen(userId: widget.userId),
      const FavoritesScreen(),
      const CartScreen(),
      OrdersScreen(userId: widget.userId),
      SettingsScreen(userId: widget.userId, onSignOut: widget.onSignOut),
    ];
    return Scaffold(
      body: screens[_index],
      bottomNavigationBar: Container(
        decoration: BoxDecoration(color: Colors.white, boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.06), blurRadius: 10, offset: const Offset(0, -2))]),
        child: SafeArea(top: false, child: SizedBox(height: 66, child: Row(children: [
          _navItem(0, Icons.storefront_outlined, Icons.storefront, 'التسوق'),
          _navItem(1, Icons.favorite_border, Icons.favorite, 'المفضلة'),
          _navItem(2, Icons.shopping_cart_outlined, Icons.shopping_cart, 'السلة', cartCount: cart.count),
          _navItem(3, Icons.receipt_long_outlined, Icons.receipt_long, 'الطلبات'),
          _navItem(4, Icons.settings_outlined, Icons.settings, 'الإعدادات'),
        ]))),
      ),
    );
  }

  Widget _navItem(int i, IconData icon, IconData activeIcon, String label, {int cartCount = 0}) {
    final selected = _index == i;
    return Expanded(child: InkWell(
      onTap: () => setState(() => _index = i),
      child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
        Container(padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 6), decoration: BoxDecoration(color: selected ? const Color(0xFFF3EAD3) : Colors.transparent, borderRadius: BorderRadius.circular(20)), child: Stack(clipBehavior: Clip.none, children: [
          Icon(selected ? activeIcon : icon, color: selected ? kGold : Colors.black87, size: 24),
          if (cartCount > 0) Positioned(right: -8, top: -6, child: Container(padding: const EdgeInsets.all(3), decoration: const BoxDecoration(color: kGold, shape: BoxShape.circle), child: Text('$cartCount', style: const TextStyle(color: Colors.white, fontSize: 9, fontWeight: FontWeight.bold)))),
        ])),
        const SizedBox(height: 2),
        Text(label, style: TextStyle(fontSize: 11, fontWeight: selected ? FontWeight.bold : FontWeight.w500, color: selected ? kGold : Colors.black87)),
      ]),
    ));
  }
}
'''
with open('customer_app/lib/screens/main_shell.dart', 'w', encoding='utf-8') as f:
    f.write(main_shell_dart)

# ===== Admin Notifications (with image picker) =====
admin_notif = r'''import 'dart:convert';
import 'dart:io';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import '../theme.dart';
import '../widgets.dart';

class NotificationsScreen extends StatefulWidget {
  const NotificationsScreen({super.key});
  @override
  State<NotificationsScreen> createState() => _NotificationsScreenState();
}

class _NotificationsScreenState extends State<NotificationsScreen> {
  final _title = TextEditingController();
  final _body = TextEditingController();
  bool _toAll = true, _sending = false;
  String? _imageB64;

  Future<void> _pickImage() async {
    final x = await ImagePicker().pickImage(source: ImageSource.gallery, imageQuality: 40, maxWidth: 600);
    if (x != null) {
      final bytes = await File(x.path).readAsBytes();
      setState(() => _imageB64 = 'data:image/jpeg;base64,${base64Encode(bytes)}');
    }
  }

  Future<void> _send() async {
    if (_title.text.trim().isEmpty || _body.text.trim().isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('العنوان والنص مطلوبان')));
      return;
    }
    setState(() => _sending = true);
    try {
      await FirebaseFirestore.instance.collection('notifications').add({
        'title': _title.text.trim(), 'body': _body.text.trim(), 'image': _imageB64 ?? '', 'target': _toAll ? 'all' : 'specific', 'userIds': [], 'createdAt': FieldValue.serverTimestamp(),
      });
      _title.clear(); _body.clear();
      setState(() => _imageB64 = null);
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('تم إرسال الإشعار ✓'), backgroundColor: kGold));
    } finally { if (mounted) setState(() => _sending = false); }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: kCream,
      appBar: AppBar(title: const Text('إرسال إشعار')),
      body: ListView(padding: const EdgeInsets.all(16), children: [
        TextField(controller: _title, decoration: const InputDecoration(labelText: 'عنوان الإشعار', hintText: 'مثال: تم إضافة قسم جديد!')),
        const SizedBox(height: 12),
        TextField(controller: _body, maxLines: 4, decoration: const InputDecoration(labelText: 'نص الإشعار', hintText: 'مثال: تم إضافة قسم العطور الجديد')),
        const SizedBox(height: 16),
        const Text('صورة الإشعار (اختياري)', style: TextStyle(fontWeight: FontWeight.bold)),
        const SizedBox(height: 8),
        GestureDetector(onTap: _pickImage, child: Container(height: 140, decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(12), border: Border.all(color: _imageB64 == null ? kGold.withOpacity(0.4) : Colors.green, width: _imageB64 == null ? 1 : 2)), child: _imageB64 == null
          ? Center(child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [Icon(Icons.add_photo_alternate_outlined, color: kGold, size: 40), const SizedBox(height: 6), const Text('اضغط لاختيار صورة', style: TextStyle(fontWeight: FontWeight.bold))]))
          : Stack(children: [
              ClipRRect(borderRadius: BorderRadius.circular(12), child: AdminImageView(_imageB64!, width: double.infinity, height: 140)),
              Positioned(top: 6, right: 6, child: GestureDetector(onTap: () => setState(() => _imageB64 = null), child: Container(padding: const EdgeInsets.all(4), decoration: const BoxDecoration(color: Colors.red, shape: BoxShape.circle), child: const Icon(Icons.close, color: Colors.white, size: 16)))),
            ]))),
        const SizedBox(height: 12),
        SwitchListTile(title: const Text('إرسال لجميع العملاء'), value: _toAll, activeColor: kGold, onChanged: (v) => setState(() => _toAll = v)),
        const SizedBox(height: 16),
        SizedBox(width: double.infinity, height: 50, child: ElevatedButton.icon(onPressed: _sending ? null : _send, icon: _sending ? const SizedBox(height: 18, width: 18, child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2)) : const Icon(Icons.send), label: const Text('إرسال الإشعار'))),
        const SizedBox(height: 24),
        const Text('الإشعارات السابقة', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
        const SizedBox(height: 8),
        StreamBuilder<QuerySnapshot>(
          stream: FirebaseFirestore.instance.collection('notifications').orderBy('createdAt', descending: true).snapshots(),
          builder: (context, snap) {
            if (!snap.hasData) return const Center(child: CircularProgressIndicator(color: kGold));
            final list = snap.data!.docs;
            if (list.isEmpty) return const Text('لا توجد إشعارات سابقة', style: TextStyle(color: Colors.grey));
            return Column(children: list.map((d) {
              final m = d.data() as Map<String, dynamic>;
              final img = (m['image'] ?? '') as String;
              return Card(child: ListTile(
                leading: img.isNotEmpty ? ClipRRect(borderRadius: BorderRadius.circular(8), child: AdminImageView(img, width: 50, height: 50)) : const Icon(Icons.notifications, color: kGold),
                title: Text(m['title'] ?? '', style: const TextStyle(fontWeight: FontWeight.bold)),
                subtitle: Text(m['body'] ?? ''),
                trailing: IconButton(icon: const Icon(Icons.delete_outline, color: Colors.red), onPressed: () async { await FirebaseFirestore.instance.collection('notifications').doc(d.id).delete(); }),
              ));
            }).toList());
          },
        ),
      ]),
    );
  }
}
'''
with open('admin_app/lib/screens/notifications_screen.dart', 'w', encoding='utf-8') as f:
    f.write(admin_notif)

# ===== Admin Banners (multi-image) =====
banners_dart = r'''import 'dart:convert';
import 'dart:io';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import '../models.dart';
import '../theme.dart';
import '../widgets.dart';

class BannersScreen extends StatelessWidget {
  const BannersScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('البنرات والعروض')),
      floatingActionButton: FloatingActionButton.extended(backgroundColor: kGold, onPressed: () => _editDialog(context, null), icon: const Icon(Icons.add), label: const Text('بنر جديد')),
      body: StreamBuilder<QuerySnapshot>(
        stream: FirebaseFirestore.instance.collection('banners').snapshots(),
        builder: (context, snap) {
          if (!snap.hasData) return const Center(child: CircularProgressIndicator(color: kGold));
          final list = snap.data!.docs.map((d) => BannerItem.fromDoc(d)).toList()..sort((a, b) => a.order.compareTo(b.order));
          if (list.isEmpty) return const Center(child: Text('لا توجد بنرات'));
          return ListView.separated(
            padding: const EdgeInsets.all(12), itemCount: list.length,
            separatorBuilder: (_, __) => const SizedBox(height: 8),
            itemBuilder: (_, i) {
              final b = list[i];
              return Card(child: Column(children: [
                AspectRatio(aspectRatio: 2.2, child: ClipRRect(borderRadius: const BorderRadius.vertical(top: Radius.circular(14)), child: AdminImageView(b.image))),
                if (b.images.length > 1) Padding(padding: const EdgeInsets.only(top: 8), child: SizedBox(height: 60, child: ListView.separated(scrollDirection: Axis.horizontal, padding: const EdgeInsets.symmetric(horizontal: 12), itemCount: b.images.length, separatorBuilder: (_, __) => const SizedBox(width: 6), itemBuilder: (_, j) => ClipRRect(borderRadius: BorderRadius.circular(6), child: AdminImageView(b.images[j], width: 60, height: 60))))),
                ListTile(
                  title: Text(b.title.isEmpty ? 'بدون عنوان' : b.title, style: const TextStyle(fontWeight: FontWeight.bold)),
                  subtitle: Text('ترتيب: ${b.order} • ${b.images.length} صورة • ${b.active ? "نشط" : "موقوف"}'),
                  trailing: Row(mainAxisSize: MainAxisSize.min, children: [
                    IconButton(icon: const Icon(Icons.edit, color: kGold), onPressed: () => _editDialog(context, b)),
                    IconButton(icon: const Icon(Icons.delete, color: Colors.red), onPressed: () async {
                      final ok = await showDialog<bool>(context: context, builder: (_) => AlertDialog(title: const Text('حذف البنر؟'), actions: [TextButton(onPressed: () => Navigator.pop(context, false), child: const Text('إلغاء')), ElevatedButton(onPressed: () => Navigator.pop(context, true), style: ElevatedButton.styleFrom(backgroundColor: Colors.red), child: const Text('حذف'))]));
                      if (ok == true) await FirebaseFirestore.instance.collection('banners').doc(b.id).delete();
                    }),
                  ]),
                ),
              ]));
            },
          );
        },
      ),
    );
  }

  Future<void> _editDialog(BuildContext context, BannerItem? b) async {
    final title = TextEditingController(text: b?.title ?? '');
    final order = TextEditingController(text: (b?.order ?? 0).toString());
    bool active = b?.active ?? true, uploading = false;
    final List<String> images = List.of(b?.images ?? const []);

    await showDialog(context: context, builder: (_) => StatefulBuilder(
      builder: (context, setState) => AlertDialog(
        title: Text(b == null ? 'بنر جديد' : 'تعديل البنر'),
        content: SingleChildScrollView(child: Column(mainAxisSize: MainAxisSize.min, children: [
          TextField(controller: title, decoration: const InputDecoration(labelText: 'العنوان (اختياري) مثال: اكتشف أناقتك|مع فيلورا')),
          const SizedBox(height: 8),
          TextField(controller: order, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: 'الترتيب')),
          SwitchListTile(title: const Text('نشط'), value: active, activeColor: kGold, onChanged: (v) => setState(() => active = v)),
          const SizedBox(height: 8),
          const Align(alignment: Alignment.centerRight, child: Text('الصور', style: TextStyle(fontWeight: FontWeight.bold))),
          const SizedBox(height: 8),
          Wrap(spacing: 8, runSpacing: 8, children: [
            ...images.asMap().entries.map((e) => Stack(children: [
              ClipRRect(borderRadius: BorderRadius.circular(8), child: AdminImageView(e.value, width: 80, height: 60)),
              Positioned(top: 0, left: 0, child: GestureDetector(onTap: () => setState(() => images.removeAt(e.key)), child: Container(padding: const EdgeInsets.all(2), decoration: const BoxDecoration(color: Colors.red, shape: BoxShape.circle), child: const Icon(Icons.close, color: Colors.white, size: 14)))),
            ])),
            GestureDetector(
              onTap: uploading ? null : () async {
                setState(() => uploading = true);
                try {
                  final x = await ImagePicker().pickImage(source: ImageSource.gallery, imageQuality: 40, maxWidth: 800);
                  if (x != null) {
                    final bytes = await File(x.path).readAsBytes();
                    setState(() => images.add('data:image/jpeg;base64,${base64Encode(bytes)}'));
                  }
                } finally { setState(() => uploading = false); }
              },
              child: Container(width: 80, height: 60, decoration: BoxDecoration(borderRadius: BorderRadius.circular(8), border: Border.all(color: kGold.withOpacity(0.4))), child: Icon(uploading ? Icons.hourglass_top : Icons.add_photo_alternate_outlined, color: kGold)),
            ),
          ]),
        ])),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context), child: const Text('إلغاء')),
          ElevatedButton(onPressed: () async {
            if (images.isEmpty) { ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('أضف صورة واحدة على الأقل'))); return; }
            final data = {'title': title.text.trim(), 'image': images.first, 'images': images, 'order': int.tryParse(order.text.trim()) ?? 0, 'active': active};
            if (b == null) { await FirebaseFirestore.instance.collection('banners').add(data); } else { await FirebaseFirestore.instance.collection('banners').doc(b.id).update(data); }
            if (context.mounted) Navigator.pop(context);
          }, child: const Text('حفظ')),
        ],
      ),
    ));
  }
}
'''
with open('admin_app/lib/screens/banners_screen.dart', 'w', encoding='utf-8') as f:
    f.write(banners_dart)

# Admin product edit comma fix
pe = 'admin_app/lib/screens/product_edit_screen.dart'
if os.path.exists(pe):
    c = open(pe, encoding='utf-8').read()
    c = c.replace("_sizes.text.split(',').map((e) => e.trim()).where((e) => e.isNotEmpty).toList()", "_sizes.text.split(RegExp('[،,]')).map((e) => e.trim()).where((e) => e.isNotEmpty).toList()")
    c = c.replace("_colors.text.split(',').map((e) => e.trim()).where((e) => e.isNotEmpty).toList()", "_colors.text.split(RegExp('[،,]')).map((e) => e.trim()).where((e) => e.isNotEmpty).toList()")
    open(pe, 'w', encoding='utf-8').write(c)

print('✅ ALL FEATURES APPLIED — final build ready')

# === Generate launcher icons (pure python, no dependencies) ===
import zlib, struct, math

def _png_chunk(tag, data):
    return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

def save_png(path, width, height, pixels):
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        for x in range(width):
            r,g,b,a = pixels[y*width + x]
            raw.extend((r,g,b,a))
    ihdr = struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0)
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n')
        f.write(_png_chunk(b'IHDR', ihdr))
        f.write(_png_chunk(b'IDAT', zlib.compress(bytes(raw), 9)))
        f.write(_png_chunk(b'IEND', b''))

def _dist_seg(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    if dx == 0 and dy == 0: return math.hypot(px - x1, py - y1)
    t = ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)
    t = max(0, min(1, t))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))

def draw_icon(transparent_bg=False):
    W = 256
    px = [(0,0,0,0)] * (W * W)
    GOLD = (201, 162, 39, 255)
    CREAM = (251, 246, 236, 255)
    WHITE = (255, 255, 255, 255)
    for y in range(W):
        for x in range(W):
            col = (0,0,0,0) if transparent_bg else CREAM
            # bag body
            if 100 <= y <= 235:
                t = (y - 100) / 135.0
                hw = 88 - 22 * t
                if abs(x - 128) <= hw:
                    col = GOLD
            # handle
            if y <= 105:
                d = math.hypot(x - 128, y - 88)
                if 40 <= d <= 52:
                    col = GOLD
            # V letter
            if 115 <= y <= 215:
                if _dist_seg(x, y, 92, 118, 128, 210) < 9 or _dist_seg(x, y, 164, 118, 128, 210) < 9:
                    col = WHITE
            px[y * W + x] = col
    return W, W, px

for app in ['customer_app', 'admin_app']:
    adir = os.path.join(app, 'assets')
    os.makedirs(adir, exist_ok=True)
    w, h, p = draw_icon(False)
    save_png(os.path.join(adir, 'icon.png'), w, h, p)
    w, h, p = draw_icon(True)
    save_png(os.path.join(adir, 'icon_fg.png'), w, h, p)

print('✅ Icons generated (golden bag with V)')
