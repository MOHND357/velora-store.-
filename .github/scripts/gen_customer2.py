import os

FILES = {
'customer_app/lib/screens/register_screen.dart': r'''import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import '../theme.dart';
import '../widgets.dart';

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
        'name': _name.text.trim(),
        'phone': _phone.text.trim(),
        'address': _address.text.trim(),
        'createdAt': FieldValue.serverTimestamp(),
      });
      widget.onDone();
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('فشل الحفظ: $e'), backgroundColor: Colors.red));
      }
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(24),
          child: Form(
            key: _formKey,
            child: Column(children: [
              const SizedBox(height: 40),
              const VeloraLogo(size: 80),
              const SizedBox(height: 24),
              const Text('مرحباً بك في فيلورا',
                style: TextStyle(fontSize: 22, fontWeight: FontWeight.bold)),
              const SizedBox(height: 8),
              Text('سجّل بياناتك للبدء بالتسوق',
                style: TextStyle(color: Colors.grey.shade700)),
              const SizedBox(height: 32),
              TextFormField(
                controller: _name,
                decoration: const InputDecoration(labelText: 'الاسم الرباعي', prefixIcon: Icon(Icons.person_outline)),
                validator: (v) => (v == null || v.trim().split(' ').length < 4) ? 'أدخل الاسم الرباعي' : null,
              ),
              const SizedBox(height: 12),
              TextFormField(
                controller: _phone,
                keyboardType: TextInputType.phone,
                decoration: const InputDecoration(labelText: 'رقم الهاتف', prefixIcon: Icon(Icons.phone_outlined)),
                validator: (v) => (v == null || v.trim().length < 8) ? 'رقم الهاتف غير صحيح' : null,
              ),
              const SizedBox(height: 12),
              TextFormField(
                controller: _address,
                maxLines: 2,
                decoration: const InputDecoration(labelText: 'عنوان السكن', prefixIcon: Icon(Icons.location_on_outlined)),
                validator: (v) => (v == null || v.trim().isEmpty) ? 'أدخل العنوان' : null,
              ),
              const SizedBox(height: 24),
              SizedBox(
                width: double.infinity,
                child: ElevatedButton(
                  onPressed: _loading ? null : _submit,
                  child: _loading
                      ? const SizedBox(height: 20, width: 20, child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2))
                      : const Text('إنشاء الحساب'),
                ),
              ),
            ]),
          ),
        ),
      ),
    );
  }
}
''',

'customer_app/lib/screens/main_shell.dart': r'''import 'package:flutter/material.dart';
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
      bottomNavigationBar: NavigationBar(
        backgroundColor: Colors.white,
        indicatorColor: kGold.withOpacity(0.2),
        selectedIndex: _index,
        onDestinationSelected: (i) => setState(() => _index = i),
        destinations: [
          const NavigationDestination(icon: Icon(Icons.storefront_outlined), selectedIcon: Icon(Icons.storefront, color: kGold), label: 'التسوق'),
          const NavigationDestination(icon: Icon(Icons.favorite_border), selectedIcon: Icon(Icons.favorite, color: kGold), label: 'المفضلة'),
          NavigationDestination(
            icon: Badge(
              isLabelVisible: cart.count > 0,
              label: Text('${cart.count}'),
              child: const Icon(Icons.shopping_cart_outlined),
            ),
            selectedIcon: Badge(
              isLabelVisible: cart.count > 0,
              label: Text('${cart.count}'),
              child: const Icon(Icons.shopping_cart, color: kGold),
            ),
            label: 'السلة',
          ),
          const NavigationDestination(icon: Icon(Icons.receipt_long_outlined), selectedIcon: Icon(Icons.receipt_long, color: kGold), label: 'الطلبات'),
          const NavigationDestination(icon: Icon(Icons.settings_outlined), selectedIcon: Icon(Icons.settings, color: kGold), label: 'الإعدادات'),
        ],
      ),
    );
  }
}
''',

'customer_app/lib/screens/home_screen.dart': r'''import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../theme.dart';
import '../widgets.dart';
import '../models.dart';
import '../providers.dart';
import 'category_screen.dart';
import 'product_detail_screen.dart';
import 'search_screen.dart';

class HomeScreen extends StatelessWidget {
  final String userId;
  const HomeScreen({super.key, required this.userId});

  @override
  Widget build(BuildContext context) {
    final fav = context.watch<FavoritesProvider>();
    return Scaffold(
      appBar: AppBar(
        title: const VeloraLogo(size: 30),
        actions: [
          IconButton(
            icon: const Icon(Icons.search),
            onPressed: () => Navigator.push(context, MaterialPageRoute(builder: (_) => SearchScreen(userId: userId))),
          ),
        ],
      ),
      body: RefreshIndicator(
        onRefresh: () async => Future.delayed(const Duration(milliseconds: 500)),
        child: ListView(
          padding: const EdgeInsets.only(bottom: 24),
          children: [
            _sectionTitle('الأقسام'),
            _categories(context),
            _sectionTitle('عروضنا'),
            _banners(),
            _sectionTitle('منتجات جديدة'),
            _productsGrid(context, fav, newest: true),
            _sectionTitle('الأكثر مبيعاً'),
            _productsGrid(context, fav, bestSeller: true),
            _sectionTitle('عروض وتخفيضات'),
            _productsGrid(context, fav, discounted: true),
          ],
        ),
      ),
    );
  }

  Widget _sectionTitle(String t) => Padding(
    padding: const EdgeInsets.fromLTRB(16, 20, 16, 8),
    child: Text(t, style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
  );

  Widget _categories(BuildContext context) => SizedBox(
    height: 100,
    child: StreamBuilder<QuerySnapshot>(
      stream: FirebaseFirestore.instance.collection('categories').snapshots(),
      builder: (context, snap) {
        if (!snap.hasData) return const Center(child: CircularProgressIndicator(color: kGold));
        final cats = snap.data!.docs.map((d) => Category.fromDoc(d)).where((c) => c.visible).toList()
          ..sort((a, b) => a.order.compareTo(b.order));
        if (cats.isEmpty) return const Center(child: Text('لا توجد أقسام بعد'));
        return ListView.separated(
          padding: const EdgeInsets.symmetric(horizontal: 16),
          scrollDirection: Axis.horizontal,
          itemCount: cats.length,
          separatorBuilder: (_, __) => const SizedBox(width: 12),
          itemBuilder: (_, i) => GestureDetector(
            onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => CategoryScreen(category: cats[i], userId: userId))),
            child: Column(children: [
              Container(
                width: 64, height: 64,
                decoration: BoxDecoration(shape: BoxShape.circle, border: Border.all(color: kGold, width: 2)),
                child: ClipOval(child: ImageView(cats[i].image, width: 64, height: 64)),
              ),
              const SizedBox(height: 6),
              SizedBox(width: 80, child: Text(cats[i].name, textAlign: TextAlign.center, maxLines: 1, overflow: TextOverflow.ellipsis, style: const TextStyle(fontSize: 12))),
            ]),
          ),
        );
      },
    ),
  );

  Widget _banners() => StreamBuilder<QuerySnapshot>(
    stream: FirebaseFirestore.instance.collection('banners').snapshots(),
    builder: (context, snap) {
      if (!snap.hasData) return const SizedBox(height: 140);
      final banners = snap.data!.docs.map((d) => BannerItem.fromDoc(d)).where((b) => b.active).toList()
        ..sort((a, b) => a.order.compareTo(b.order));
      if (banners.isEmpty) return const Padding(padding: EdgeInsets.all(16), child: Text('لا توجد عروض حالياً', style: TextStyle(color: Colors.grey)));
      return SizedBox(
        height: 160,
        child: PageView.builder(
          padEnds: false,
          controller: PageController(viewportFraction: 0.88),
          itemCount: banners.length,
          itemBuilder: (_, i) => Padding(
            padding: const EdgeInsets.symmetric(horizontal: 8),
            child: ClipRRect(
              borderRadius: BorderRadius.circular(16),
              child: Stack(fit: StackFit.expand, children: [
                ImageView(banners[i].image),
                if (banners[i].title.isNotEmpty)
                  Container(
                    color: Colors.black.withOpacity(0.35),
                    alignment: Alignment.bottomRight,
                    padding: const EdgeInsets.all(12),
                    child: Text(banners[i].title, style: const TextStyle(color: Colors.white, fontWeight: FontWeight.bold, fontSize: 16)),
                  ),
              ]),
            ),
          ),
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
        if (bestSeller) {
          products.sort((a, b) => b.soldCount.compareTo(a.soldCount));
        } else if (newest) {
          products.sort((a, b) => b.id.compareTo(a.id));
        }
        products = products.take(12).toList();
        if (products.isEmpty) return const Padding(padding: EdgeInsets.all(16), child: Text('لا توجد منتجات', style: TextStyle(color: Colors.grey)));
        return GridView.builder(
          shrinkWrap: true,
          physics: const NeverScrollableScrollPhysics(),
          padding: const EdgeInsets.symmetric(horizontal: 16),
          gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(crossAxisCount: 2, mainAxisSpacing: 12, crossAxisSpacing: 12, childAspectRatio: 0.68),
          itemCount: products.length,
          itemBuilder: (_, i) => ProductCard(
            product: products[i],
            isFav: fav.isFav(products[i].id),
            onToggleFav: () => fav.toggle(products[i].id),
            onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => ProductDetailScreen(product: products[i], userId: userId))),
          ),
        );
      },
    );
  }
}
''',

'customer_app/lib/screens/category_screen.dart': r'''import 'package:cloud_firestore/cloud_firestore.dart';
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
      appBar: AppBar(title: Text(category.name)),
      body: StreamBuilder<QuerySnapshot>(
        stream: FirebaseFirestore.instance.collection('products').snapshots(),
        builder: (context, snap) {
          if (!snap.hasData) return const Center(child: CircularProgressIndicator(color: kGold));
          final products = snap.data!.docs.map((d) => Product.fromDoc(d)).where((p) => p.visible && p.categoryId == category.id).toList();
          if (products.isEmpty) return const Center(child: Text('لا توجد منتجات في هذا القسم'));
          return GridView.builder(
            padding: const EdgeInsets.all(12),
            gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(crossAxisCount: 2, mainAxisSpacing: 12, crossAxisSpacing: 12, childAspectRatio: 0.68),
            itemCount: products.length,
            itemBuilder: (_, i) => ProductCard(
              product: products[i],
              isFav: fav.isFav(products[i].id),
              onToggleFav: () => fav.toggle(products[i].id),
              onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => ProductDetailScreen(product: products[i], userId: userId))),
            ),
          );
        },
      ),
    );
  }
}
''',

'customer_app/lib/screens/product_detail_screen.dart': r'''import 'package:flutter/material.dart';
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
    return Scaffold(
      appBar: AppBar(
        title: Text(p.name, overflow: TextOverflow.ellipsis),
        actions: [
          IconButton(
            icon: Icon(fav.isFav(p.id) ? Icons.favorite : Icons.favorite_border, color: fav.isFav(p.id) ? Colors.red : kGold),
            onPressed: () => fav.toggle(p.id),
          ),
        ],
      ),
      body: ListView(children: [
        AspectRatio(
          aspectRatio: 1,
          child: p.images.isEmpty
              ? const ImageView('')
              : PageView.builder(
                  itemCount: p.images.length,
                  onPageChanged: (i) => setState(() => _imgIdx = i),
                  itemBuilder: (_, i) => ImageView(p.images[i]),
                ),
        ),
        if (p.images.length > 1)
          Padding(
            padding: const EdgeInsets.all(8),
            child: Row(mainAxisAlignment: MainAxisAlignment.center,
              children: List.generate(p.images.length, (i) => Container(
                margin: const EdgeInsets.all(3), width: 8, height: 8,
                decoration: BoxDecoration(shape: BoxShape.circle, color: i == _imgIdx ? kGold : Colors.grey.shade300),
              )),
            ),
          ),
        Padding(
          padding: const EdgeInsets.all(16),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(p.name, style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
            const SizedBox(height: 8),
            Row(children: [
              Text('${p.price.toStringAsFixed(0)} ر.س', style: const TextStyle(color: kGold, fontWeight: FontWeight.bold, fontSize: 22)),
              if (p.hasDiscount) ...[
                const SizedBox(width: 8),
                Text('${p.oldPrice!.toStringAsFixed(0)} ر.س', style: const TextStyle(color: Colors.grey, decoration: TextDecoration.lineThrough)),
              ],
            ]),
            const SizedBox(height: 8),
            if (!p.inStock) const Text('نفذت الكمية', style: TextStyle(color: Colors.red, fontWeight: FontWeight.bold)),
            const SizedBox(height: 12),
            if (p.description.isNotEmpty) ...[
              const Text('الوصف', style: TextStyle(fontWeight: FontWeight.bold)),
              const SizedBox(height: 4),
              Text(p.description),
              const SizedBox(height: 16),
            ],
            if (p.sizes.isNotEmpty) ...[
              const Text('المقاس', style: TextStyle(fontWeight: FontWeight.bold)),
              const SizedBox(height: 8),
              Wrap(spacing: 8, children: p.sizes.map((s) => ChoiceChip(
                label: Text(s), selected: _selectedSize == s, selectedColor: kGold.withOpacity(0.3),
                onSelected: (_) => setState(() => _selectedSize = s),
              )).toList()),
              const SizedBox(height: 16),
            ],
            if (p.colors.isNotEmpty) ...[
              const Text('اللون', style: TextStyle(fontWeight: FontWeight.bold)),
              const SizedBox(height: 8),
              Wrap(spacing: 8, children: p.colors.map((c) => ChoiceChip(
                label: Text(c), selected: _selectedColor == c, selectedColor: kGold.withOpacity(0.3),
                onSelected: (_) => setState(() => _selectedColor = c),
              )).toList()),
              const SizedBox(height: 16),
            ],
            Row(children: [
              const Text('الكمية', style: TextStyle(fontWeight: FontWeight.bold)),
              const SizedBox(width: 12),
              IconButton(icon: const Icon(Icons.remove_circle_outline), onPressed: _qty > 1 ? () => setState(() => _qty--) : null),
              Text('$_qty', style: const TextStyle(fontSize: 16)),
              IconButton(icon: const Icon(Icons.add_circle_outline), onPressed: _qty < p.quantity ? () => setState(() => _qty++) : null),
              Text('(متوفر ${p.quantity})', style: const TextStyle(color: Colors.grey, fontSize: 12)),
            ]),
          ]),
        ),
      ]),
      bottomNavigationBar: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(12),
          child: ElevatedButton.icon(
            icon: const Icon(Icons.add_shopping_cart),
            label: const Text('أضف إلى السلة'),
            onPressed: p.inStock ? () => _addToCart(context) : null,
          ),
        ),
      ),
    );
  }

  void _addToCart(BuildContext context) {
    if (widget.product.sizes.isNotEmpty && _selectedSize == null) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('اختر المقاس')));
      return;
    }
    if (widget.product.colors.isNotEmpty && _selectedColor == null) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('اختر اللون')));
      return;
    }
    context.read<CartProvider>().add(CartItem(
      productId: widget.product.id,
      name: widget.product.name,
      price: widget.product.price,
      size: _selectedSize ?? '',
      color: _selectedColor ?? '',
      quantity: _qty,
      image: widget.product.images.isNotEmpty ? widget.product.images.first : '',
    ));
    ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('تم الإضافة إلى السلة'), backgroundColor: kGold));
    Navigator.pop(context);
  }
}
''',

'customer_app/lib/screens/search_screen.dart': r'''import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../models.dart';
import '../providers.dart';
import '../theme.dart';
import '../widgets.dart';
import 'product_detail_screen.dart';

class SearchScreen extends StatefulWidget {
  final String userId;
  const SearchScreen({super.key, required this.userId});
  @override
  State<SearchScreen> createState() => _SearchScreenState();
}

class _SearchScreenState extends State<SearchScreen> {
  final _ctrl = TextEditingController();
  String _q = '';
  @override
  Widget build(BuildContext context) {
    final fav = context.watch<FavoritesProvider>();
    return Scaffold(
      appBar: AppBar(
        title: TextField(
          controller: _ctrl, autofocus: true,
          decoration: const InputDecoration(hintText: 'ابحث عن منتج...', border: InputBorder.none),
          onSubmitted: (v) => setState(() => _q = v.trim()),
        ),
        actions: [
          IconButton(icon: const Icon(Icons.search), onPressed: () => setState(() => _q = _ctrl.text.trim())),
        ],
      ),
      body: _q.isEmpty
          ? const Center(child: Text('اكتب كلمة للبحث', style: TextStyle(color: Colors.grey)))
          : StreamBuilder<QuerySnapshot>(
              stream: FirebaseFirestore.instance.collection('products').snapshots(),
              builder: (context, snap) {
                if (!snap.hasData) return const Center(child: CircularProgressIndicator(color: kGold));
                final list = snap.data!.docs.map((d) => Product.fromDoc(d)).where((p) => p.visible && p.name.toLowerCase().contains(_q.toLowerCase())).toList();
                if (list.isEmpty) return const Center(child: Text('لا توجد نتائج'));
                return GridView.builder(
                  padding: const EdgeInsets.all(12),
                  gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(crossAxisCount: 2, mainAxisSpacing: 12, crossAxisSpacing: 12, childAspectRatio: 0.68),
                  itemCount: list.length,
                  itemBuilder: (_, i) => ProductCard(
                    product: list[i],
                    isFav: fav.isFav(list[i].id),
                    onToggleFav: () => fav.toggle(list[i].id),
                    onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => ProductDetailScreen(product: list[i], userId: widget.userId))),
                  ),
                );
              },
            ),
    );
  }
}
''',

'customer_app/lib/screens/favorites_screen.dart': r'''import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../models.dart';
import '../providers.dart';
import '../theme.dart';
import '../widgets.dart';
import 'product_detail_screen.dart';

class FavoritesScreen extends StatelessWidget {
  const FavoritesScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final fav = context.watch<FavoritesProvider>();
    return Scaffold(
      appBar: AppBar(title: const Text('المفضلة')),
      body: fav.ids.isEmpty
          ? const Center(child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
              Icon(Icons.favorite_border, size: 64, color: Colors.grey),
              SizedBox(height: 8),
              Text('لا توجد منتجات في المفضلة', style: TextStyle(color: Colors.grey)),
            ]))
          : StreamBuilder<QuerySnapshot>(
              stream: FirebaseFirestore.instance.collection('products').snapshots(),
              builder: (context, snap) {
                if (!snap.hasData) return const Center(child: CircularProgressIndicator(color: kGold));
                final list = snap.data!.docs.map((d) => Product.fromDoc(d)).where((p) => fav.ids.contains(p.id)).toList();
                if (list.isEmpty) return const Center(child: Text('المفضلة فارغة'));
                return GridView.builder(
                  padding: const EdgeInsets.all(12),
                  gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(crossAxisCount: 2, mainAxisSpacing: 12, crossAxisSpacing: 12, childAspectRatio: 0.68),
                  itemCount: list.length,
                  itemBuilder: (_, i) => ProductCard(
                    product: list[i],
                    isFav: true,
                    onToggleFav: () => fav.toggle(list[i].id),
                    onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => ProductDetailScreen(product: list[i], userId: fav.userId))),
                  ),
                );
              },
            ),
    );
  }
}
''',

'customer_app/lib/screens/cart_screen.dart': r'''import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers.dart';
import '../theme.dart';
import '../widgets.dart';
import 'checkout_screen.dart';

class CartScreen extends StatelessWidget {
  const CartScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final cart = context.watch<CartProvider>();
    return Scaffold(
      appBar: AppBar(title: const Text('سلة المشتريات')),
      body: cart.items.isEmpty
          ? const Center(child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
              Icon(Icons.shopping_cart_outlined, size: 64, color: Colors.grey),
              SizedBox(height: 8),
              Text('السلة فارغة', style: TextStyle(color: Colors.grey)),
            ]))
          : Column(children: [
              Expanded(
                child: ListView.separated(
                  padding: const EdgeInsets.all(12),
                  itemCount: cart.items.length,
                  separatorBuilder: (_, __) => const SizedBox(height: 8),
                  itemBuilder: (_, i) {
                    final it = cart.items[i];
                    return Card(
                      child: Padding(
                        padding: const EdgeInsets.all(10),
                        child: Row(children: [
                          ClipRRect(borderRadius: BorderRadius.circular(8), child: ImageView(it.image, width: 70, height: 70)),
                          const SizedBox(width: 12),
                          Expanded(
                            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                              Text(it.name, style: const TextStyle(fontWeight: FontWeight.bold)),
                              const SizedBox(height: 4),
                              Text([it.size, it.color].where((e) => e.isNotEmpty).join(' • '), style: const TextStyle(color: Colors.grey, fontSize: 12)),
                              const SizedBox(height: 4),
                              Text('${it.price.toStringAsFixed(0)} ر.س', style: const TextStyle(color: kGold, fontWeight: FontWeight.bold)),
                            ]),
                          ),
                          Column(children: [
                            IconButton(icon: const Icon(Icons.delete_outline, color: Colors.red), onPressed: () => cart.remove(i)),
                            Row(mainAxisSize: MainAxisSize.min, children: [
                              IconButton(icon: const Icon(Icons.remove, size: 18), onPressed: () => cart.updateQty(i, it.quantity - 1)),
                              Text('${it.quantity}'),
                              IconButton(icon: const Icon(Icons.add, size: 18), onPressed: () => cart.updateQty(i, it.quantity + 1)),
                            ]),
                          ]),
                        ]),
                      ),
                    );
                  },
                ),
              ),
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(color: Colors.white, border: Border(top: BorderSide(color: kGold.withOpacity(0.3)))),
                child: Column(children: [
                  Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
                    const Text('الإجمالي', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                    Text('${cart.total.toStringAsFixed(0)} ر.س', style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold, color: kGold)),
                  ]),
                  const SizedBox(height: 12),
                  SizedBox(
                    width: double.infinity,
                    child: ElevatedButton(
                      onPressed: () => Navigator.push(context, MaterialPageRoute(builder: (_) => CheckoutScreen(userId: cart.userId))),
                      child: const Text('إتمام الشراء'),
                    ),
                  ),
                ]),
              ),
            ]),
    );
  }
}
''',

'customer_app/lib/screens/checkout_screen.dart': r'''import 'dart:convert';
import 'dart:io';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'package:provider/provider.dart';
import '../models.dart';
import '../providers.dart';
import '../theme.dart';
import '../widgets.dart';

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
    if (mounted) {
      setState(() {
        _user = doc.exists ? UserProfile.fromDoc(doc) : null;
        _loading = false;
      });
    }
  }

  Future<void> _pickProof() async {
    final picker = ImagePicker();
    final x = await picker.pickImage(source: ImageSource.gallery, imageQuality: 40, maxWidth: 600);
    if (x != null) {
      final bytes = await File(x.path).readAsBytes();
      final b64 = base64Encode(bytes);
      setState(() => _proofB64 = 'data:image/jpeg;base64,$b64');
    }
  }

  Future<void> _submit() async {
    final cart = context.read<CartProvider>();
    if (cart.items.isEmpty) return;
    if (_user == null) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('بيانات الحساب ناقصة')));
      return;
    }
    if (_method == null) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('اختر وسيلة دفع')));
      return;
    }
    if (_proofB64 == null) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('ارفع صورة إثبات الدفع')));
      return;
    }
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
          'userId': widget.userId,
          'customerName': _user!.name,
          'phone': _user!.phone,
          'address': _user!.address,
          'items': cart.items.map((e) => OrderItem(productId: e.productId, name: e.name, price: e.price, size: e.size, color: e.color, quantity: e.quantity, image: e.image).toMap()).toList(),
          'total': cart.total,
          'status': 'payment_review',
          'paymentMethodId': _method!.id,
          'paymentMethodName': _method!.name,
          'paymentProofUrl': _proofB64,
          'createdAt': FieldValue.serverTimestamp(),
          'updatedAt': FieldValue.serverTimestamp(),
        });
      });
      cart.clear();
      if (!mounted) return;
      await showDialog(context: context, builder: (_) => AlertDialog(
        title: const Text('تم إرسال الطلب'),
        content: const Text('سيتم مراجعة الدفع وتأكيد الطلب قريباً.'),
        actions: [TextButton(onPressed: () => Navigator.pop(context), child: const Text('حسناً'))],
      ));
      if (mounted) Navigator.pop(context);
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('فشل: $e'), backgroundColor: Colors.red));
    } finally {
      if (mounted) setState(() => _submitting = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final cart = context.watch<CartProvider>();
    return Scaffold(
      appBar: AppBar(title: const Text('الدفع وإتمام الطلب')),
      body: _loading
          ? const Center(child: CircularProgressIndicator(color: kGold))
          : ListView(padding: const EdgeInsets.all(16), children: [
              const Text('بيانات العميل', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
              const SizedBox(height: 8),
              Card(child: Padding(padding: const EdgeInsets.all(12), child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text('الاسم: ${_user?.name ?? "-"}'),
                Text('الهاتف: ${_user?.phone ?? "-"}'),
                Text('العنوان: ${_user?.address ?? "-"}'),
              ]))),
              const SizedBox(height: 16),
              const Text('وسيلة الدفع', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
              const SizedBox(height: 8),
              StreamBuilder<QuerySnapshot>(
                stream: FirebaseFirestore.instance.collection('payment_methods').snapshots(),
                builder: (context, snap) {
                  if (!snap.hasData) return const Center(child: CircularProgressIndicator(color: kGold));
                  final list = snap.data!.docs.map((d) => PaymentMethod.fromDoc(d)).where((m) => m.active).toList()
                    ..sort((a, b) => a.order.compareTo(b.order));
                  if (list.isEmpty) return const Text('لا توجد وسائل دفع متاحة حالياً');
                  return Column(children: list.map((m) => Card(
                    child: RadioListTile<String>(
                      value: m.id,
                      groupValue: _method?.id,
                      onChanged: (_) => setState(() => _method = m),
                      title: Text(m.name, style: const TextStyle(fontWeight: FontWeight.bold)),
                      subtitle: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                        Text('رقم الحساب: ${m.accountNumber}'),
                        Text('صاحب الحساب: ${m.accountHolder}'),
                      ]),
                    ),
                  )).toList());
                },
              ),
              if (_method != null) ...[
                const SizedBox(height: 12),
                Card(
                  color: kGold.withOpacity(0.08),
                  child: Padding(padding: const EdgeInsets.all(12), child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    const Text('تعليمات الدفع', style: TextStyle(fontWeight: FontWeight.bold)),
                    const SizedBox(height: 6),
                    Text('حوّل مبلغ ${cart.total.toStringAsFixed(0)} ر.س إلى:'),
                    Text('${_method!.name} - ${_method!.accountNumber}'),
                    Text('باسم: ${_method!.accountHolder}'),
                    const SizedBox(height: 6),
                    const Text('ثم ارفع صورة إثبات التحويل أدناه.'),
                  ])),
                ),
              ],
              const SizedBox(height: 16),
              const Text('إثبات الدفع', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
              const SizedBox(height: 8),
              InkWell(
                onTap: _pickProof,
                child: Container(
                  height: 120,
                  decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(12), border: Border.all(color: kGold.withOpacity(0.4))),
                  child: _proofB64 == null
                      ? const Center(child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
                          Icon(Icons.upload, color: kGold),
                          Text('اضغط لرفع صورة الإثبات'),
                        ]))
                      : ClipRRect(borderRadius: BorderRadius.circular(12), child: ImageView(_proofB64!, fit: BoxFit.cover)),
                ),
              ),
              const SizedBox(height: 20),
              SizedBox(
                width: double.infinity,
                child: ElevatedButton(
                  onPressed: _submitting ? null : _submit,
                  child: _submitting
                      ? const SizedBox(height: 20, width: 20, child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2))
                      : Text('تأكيد وإرسال الطلب (${cart.total.toStringAsFixed(0)} ر.س)'),
                ),
              ),
            ]),
    );
  }
}
''',

'customer_app/lib/screens/orders_screen.dart': r'''import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import '../models.dart';
import '../theme.dart';
import 'order_detail_screen.dart';

class OrdersScreen extends StatelessWidget {
  final String userId;
  const OrdersScreen({super.key, required this.userId});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('طلباتي')),
      body: StreamBuilder<QuerySnapshot>(
        stream: FirebaseFirestore.instance.collection('orders').snapshots(),
        builder: (context, snap) {
          if (!snap.hasData) return const Center(child: CircularProgressIndicator(color: kGold));
          final list = snap.data!.docs.map((d) => Order.fromDoc(d)).where((o) => o.userId == userId).toList()
            ..sort((a, b) => b.createdAt.compareTo(a.createdAt));
          if (list.isEmpty) return const Center(child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
            Icon(Icons.receipt_long_outlined, size: 64, color: Colors.grey),
            Text('لا توجد طلبات', style: TextStyle(color: Colors.grey)),
          ]));
          return ListView.separated(
            padding: const EdgeInsets.all(12),
            itemCount: list.length,
            separatorBuilder: (_, __) => const SizedBox(height: 8),
            itemBuilder: (_, i) {
              final o = list[i];
              return Card(
                child: ListTile(
                  onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => OrderDetailScreen(order: o))),
                  title: Text('طلب #${o.id.substring(0, 6)}', style: const TextStyle(fontWeight: FontWeight.bold)),
                  subtitle: Text('${o.items.length} منتج • ${o.total.toStringAsFixed(0)} ر.س'),
                  trailing: Container(
                    padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                    decoration: BoxDecoration(color: kGold.withOpacity(0.15), borderRadius: BorderRadius.circular(8)),
                    child: Text(orderStatusLabels[o.status] ?? o.status, style: const TextStyle(fontSize: 12, color: kGold, fontWeight: FontWeight.bold)),
                  ),
                ),
              );
            },
          );
        },
      ),
    );
  }
}
''',

'customer_app/lib/screens/order_detail_screen.dart': r'''import 'package:flutter/material.dart';
import '../models.dart';
import '../theme.dart';
import '../widgets.dart';

class OrderDetailScreen extends StatelessWidget {
  final Order order;
  const OrderDetailScreen({super.key, required this.order});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('طلب #${order.id.substring(0, 6)}')),
      body: ListView(padding: const EdgeInsets.all(16), children: [
        Card(child: Padding(padding: const EdgeInsets.all(12), child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
            const Text('الحالة', style: TextStyle(fontWeight: FontWeight.bold)),
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
              decoration: BoxDecoration(color: kGold.withOpacity(0.2), borderRadius: BorderRadius.circular(8)),
              child: Text(orderStatusLabels[order.status] ?? order.status, style: const TextStyle(color: kGold, fontWeight: FontWeight.bold)),
            ),
          ]),
          const SizedBox(height: 8),
          Text('التاريخ: ${order.createdAt.toString().substring(0, 16)}'),
          Text('وسيلة الدفع: ${order.paymentMethodName}'),
          if (order.deliveryNote != null && order.deliveryNote!.isNotEmpty) Text('ملاحظة التوصيل: ${order.deliveryNote}'),
        ]))),
        const SizedBox(height: 12),
        const Text('المنتجات', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
        const SizedBox(height: 8),
        ...order.items.map((it) => Card(
          child: ListTile(
            leading: ClipRRect(borderRadius: BorderRadius.circular(8), child: ImageView(it.image, width: 50, height: 50)),
            title: Text(it.name),
            subtitle: Text('${[it.size, it.color].where((e) => e.isNotEmpty).join(" • ")} • الكمية: ${it.quantity}'),
            trailing: Text('${(it.price * it.quantity).toStringAsFixed(0)} ر.س', style: const TextStyle(color: kGold, fontWeight: FontWeight.bold)),
          ),
        )),
        const SizedBox(height: 12),
        Card(color: kGold.withOpacity(0.1), child: Padding(padding: const EdgeInsets.all(16), child: Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
          const Text('الإجمالي', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
          Text('${order.total.toStringAsFixed(0)} ر.س', style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 18, color: kGold)),
        ]))),
        if (order.paymentProofUrl != null) ...[
          const SizedBox(height: 12),
          const Text('إثبات الدفع', style: TextStyle(fontWeight: FontWeight.bold)),
          const SizedBox(height: 8),
          ClipRRect(borderRadius: BorderRadius.circular(12), child: ImageView(order.paymentProofUrl!)),
        ],
      ]),
    );
  }
}
''',

'customer_app/lib/screens/settings_screen.dart': r'''import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import '../models.dart';
import '../theme.dart';

class SettingsScreen extends StatefulWidget {
  final String userId;
  final Future<void> Function() onSignOut;
  const SettingsScreen({super.key, required this.userId, required this.onSignOut});
  @override
  State<SettingsScreen> createState() => _SettingsScreenState();
}

class _SettingsScreenState extends State<SettingsScreen> {
  UserProfile? _profile;
  bool _loading = true;

  @override
  void initState() { super.initState(); _load(); }

  Future<void> _load() async {
    final doc = await FirebaseFirestore.instance.collection('users').doc(widget.userId).get();
    if (mounted) setState(() {
      _profile = doc.exists ? UserProfile.fromDoc(doc) : null;
      _loading = false;
    });
  }

  Future<void> _edit() async {
    final name = TextEditingController(text: _profile?.name ?? '');
    final phone = TextEditingController(text: _profile?.phone ?? '');
    final address = TextEditingController(text: _profile?.address ?? '');
    final ok = await showDialog<bool>(context: context, builder: (_) => AlertDialog(
      title: const Text('تعديل البيانات'),
      content: SingleChildScrollView(child: Column(mainAxisSize: MainAxisSize.min, children: [
        TextField(controller: name, decoration: const InputDecoration(labelText: 'الاسم')),
        const SizedBox(height: 8),
        TextField(controller: phone, decoration: const InputDecoration(labelText: 'الهاتف')),
        const SizedBox(height: 8),
        TextField(controller: address, maxLines: 2, decoration: const InputDecoration(labelText: 'العنوان')),
      ])),
      actions: [
        TextButton(onPressed: () => Navigator.pop(context, false), child: const Text('إلغاء')),
        ElevatedButton(onPressed: () => Navigator.pop(context, true), child: const Text('حفظ')),
      ],
    ));
    if (ok == true) {
      await FirebaseFirestore.instance.collection('users').doc(widget.userId).update({
        'name': name.text.trim(),
        'phone': phone.text.trim(),
        'address': address.text.trim(),
      });
      _load();
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('تم التحديث'), backgroundColor: kGold));
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('الإعدادات')),
      body: _loading ? const Center(child: CircularProgressIndicator(color: kGold))
        : ListView(children: [
            const SizedBox(height: 16),
            if (_profile != null) Card(
              margin: const EdgeInsets.symmetric(horizontal: 16),
              child: Padding(padding: const EdgeInsets.all(16), child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(_profile!.name, style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
                const SizedBox(height: 4),
                Text('📱 ${_profile!.phone}'),
                Text('📍 ${_profile!.address}'),
              ])),
            ),
            const SizedBox(height: 16),
            ListTile(leading: const Icon(Icons.edit_outlined, color: kGold), title: const Text('تعديل بيانات الحساب'), onTap: _edit),
            const Divider(),
            ListTile(
              leading: const Icon(Icons.privacy_tip_outlined, color: kGold),
              title: const Text('سياسة الخصوصية'),
              onTap: () => showDialog(context: context, builder: (_) => AlertDialog(
                title: const Text('سياسة الخصوصية'),
                content: const Text('نستخدم بياناتك (الاسم، الهاتف، العنوان) لمعالجة الطلبات والتوصيل فقط. لا نشاركها مع أي طرف ثالث. تحفظ البيانات بأمان في Firebase.'),
                actions: [TextButton(onPressed: () => Navigator.pop(context), child: const Text('حسناً'))],
              )),
            ),
            const ListTile(leading: Icon(Icons.info_outline, color: kGold), title: Text('حول التطبيق'), subtitle: Text('VELORA فيلورا - الإصدار 1.0.0')),
            const Divider(),
            ListTile(
              leading: const Icon(Icons.logout, color: Colors.red),
              title: const Text('تسجيل الخروج', style: TextStyle(color: Colors.red)),
              onTap: () async {
                final ok = await showDialog<bool>(context: context, builder: (_) => AlertDialog(
                  title: const Text('تسجيل الخروج'),
                  content: const Text('سيتم مسح بيانات حسابك من هذا الجهاز. متابعة؟'),
                  actions: [
                    TextButton(onPressed: () => Navigator.pop(context, false), child: const Text('إلغاء')),
                    ElevatedButton(onPressed: () => Navigator.pop(context, true), child: const Text('تسجيل الخروج')),
                  ],
                ));
                if (ok == true) widget.onSignOut();
              },
            ),
          ]),
    );
  }
}
''',
}

for p, c in FILES.items():
    os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(c)
print(f'✅ customer part 2: {len(FILES)} screens')
