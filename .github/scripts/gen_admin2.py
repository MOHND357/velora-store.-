import os

FILES = {
'admin_app/lib/screens/products_screen.dart': r'''import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import '../models.dart';
import '../theme.dart';
import '../widgets.dart';
import 'product_edit_screen.dart';

class ProductsScreen extends StatelessWidget {
  const ProductsScreen({super.key});
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('إدارة المنتجات')),
      floatingActionButton: FloatingActionButton.extended(
        backgroundColor: kGold,
        onPressed: () => Navigator.push(context, MaterialPageRoute(builder: (_) => const ProductEditScreen())),
        icon: const Icon(Icons.add),
        label: const Text('منتج جديد'),
      ),
      body: StreamBuilder<QuerySnapshot>(
        stream: FirebaseFirestore.instance.collection('products').snapshots(),
        builder: (context, snap) {
          if (!snap.hasData) return const Center(child: CircularProgressIndicator(color: kGold));
          final list = snap.data!.docs.map((d) => Product.fromDoc(d)).toList();
          if (list.isEmpty) return const Center(child: Text('لا توجد منتجات'));
          return ListView.separated(
            padding: const EdgeInsets.all(12),
            itemCount: list.length,
            separatorBuilder: (_, __) => const SizedBox(height: 8),
            itemBuilder: (_, i) {
              final p = list[i];
              return Card(child: ListTile(
                leading: ClipRRect(borderRadius: BorderRadius.circular(8), child: AdminImageView(p.images.isNotEmpty ? p.images.first : '', width: 50, height: 50)),
                title: Text(p.name, style: const TextStyle(fontWeight: FontWeight.bold)),
                subtitle: Text('${p.categoryName} • ${p.price.toStringAsFixed(0)} ر.س • ${p.quantity > 0 ? "متوفر ${p.quantity}" : "نفد"} ${!p.visible ? "• مخفي" : ""}', style: TextStyle(color: p.quantity == 0 ? Colors.red : Colors.grey, fontSize: 12)),
                trailing: PopupMenuButton<String>(
                  onSelected: (v) async {
                    if (v == 'edit') {
                      Navigator.push(context, MaterialPageRoute(builder: (_) => ProductEditScreen(product: p)));
                    } else if (v == 'toggle') {
                      await FirebaseFirestore.instance.collection('products').doc(p.id).update({'visible': !p.visible});
                    } else if (v == 'delete') {
                      final ok = await showDialog<bool>(context: context, builder: (_) => AlertDialog(
                        title: const Text('حذف المنتج؟'),
                        content: Text(p.name),
                        actions: [
                          TextButton(onPressed: () => Navigator.pop(context, false), child: const Text('إلغاء')),
                          ElevatedButton(onPressed: () => Navigator.pop(context, true), style: ElevatedButton.styleFrom(backgroundColor: Colors.red), child: const Text('حذف')),
                        ],
                      ));
                      if (ok == true) {
                        await FirebaseFirestore.instance.collection('products').doc(p.id).delete();
                      }
                    }
                  },
                  itemBuilder: (_) => [
                    const PopupMenuItem(value: 'edit', child: Text('تعديل')),
                    PopupMenuItem(value: 'toggle', child: Text(p.visible ? 'إخفاء' : 'إظهار')),
                    const PopupMenuItem(value: 'delete', child: Text('حذف', style: TextStyle(color: Colors.red))),
                  ],
                ),
              ));
            },
          );
        },
      ),
    );
  }
}
''',

'admin_app/lib/screens/product_edit_screen.dart': r'''import 'dart:convert';
import 'dart:io';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import '../models.dart';
import '../theme.dart';
import '../widgets.dart';

class ProductEditScreen extends StatefulWidget {
  final Product? product;
  const ProductEditScreen({super.key, this.product});
  @override
  State<ProductEditScreen> createState() => _ProductEditScreenState();
}

class _ProductEditScreenState extends State<ProductEditScreen> {
  late final _name = TextEditingController(text: widget.product?.name ?? '');
  late final _desc = TextEditingController(text: widget.product?.description ?? '');
  late final _price = TextEditingController(text: widget.product?.price.toString() ?? '');
  late final _oldPrice = TextEditingController(text: widget.product?.oldPrice?.toString() ?? '');
  late final _qty = TextEditingController(text: widget.product?.quantity.toString() ?? '0');
  late final _sizes = TextEditingController(text: widget.product?.sizes.join(', ') ?? '');
  late final _colors = TextEditingController(text: widget.product?.colors.join(', ') ?? '');
  List<String> _images = [];
  String? _categoryId;
  String _categoryName = '';
  bool _visible = true;
  bool _saving = false;

  @override
  void initState() {
    super.initState();
    _images = List.of(widget.product?.images ?? []);
    _categoryId = widget.product?.categoryId;
    _categoryName = widget.product?.categoryName ?? '';
    _visible = widget.product?.visible ?? true;
  }

  Future<void> _pickImage() async {
    final x = await ImagePicker().pickImage(source: ImageSource.gallery, imageQuality: 40, maxWidth: 600);
    if (x == null) return;
    final bytes = await File(x.path).readAsBytes();
    setState(() => _images.add('data:image/jpeg;base64,${base64Encode(bytes)}'));
  }

  Future<void> _save() async {
    if (_name.text.trim().isEmpty || _price.text.trim().isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('الاسم والسعر مطلوبان')));
      return;
    }
    if (_categoryId == null) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('اختر القسم')));
      return;
    }
    setState(() => _saving = true);
    try {
      final fs = FirebaseFirestore.instance;
      final price = double.tryParse(_price.text.trim()) ?? 0;
      final oldPrice = _oldPrice.text.trim().isEmpty ? null : double.tryParse(_oldPrice.text.trim());
      final hasDiscount = oldPrice != null && oldPrice > price;
      final data = {
        'name': _name.text.trim(),
        'description': _desc.text.trim(),
        'price': price,
        'oldPrice': oldPrice,
        'hasDiscount': hasDiscount,
        'sizes': _sizes.text.split(',').map((e) => e.trim()).where((e) => e.isNotEmpty).toList(),
        'colors': _colors.text.split(',').map((e) => e.trim()).where((e) => e.isNotEmpty).toList(),
        'images': _images,
        'quantity': int.tryParse(_qty.text.trim()) ?? 0,
        'categoryId': _categoryId,
        'categoryName': _categoryName,
        'visible': _visible,
      };
      if (widget.product == null) {
        data['soldCount'] = 0;
        data['createdAt'] = FieldValue.serverTimestamp();
        await fs.collection('products').add(data);
      } else {
        await fs.collection('products').doc(widget.product!.id).update(data);
      }
      if (mounted) Navigator.pop(context);
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('فشل الحفظ: $e'), backgroundColor: Colors.red));
    } finally {
      if (mounted) setState(() => _saving = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(widget.product == null ? 'منتج جديد' : 'تعديل المنتج')),
      body: ListView(padding: const EdgeInsets.all(16), children: [
        TextField(controller: _name, decoration: const InputDecoration(labelText: 'اسم المنتج')),
        const SizedBox(height: 12),
        TextField(controller: _desc, maxLines: 3, decoration: const InputDecoration(labelText: 'الوصف')),
        const SizedBox(height: 12),
        Row(children: [
          Expanded(child: TextField(controller: _price, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: 'السعر'))),
          const SizedBox(width: 8),
          Expanded(child: TextField(controller: _oldPrice, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: 'السعر قبل الخصم'))),
        ]),
        const SizedBox(height: 12),
        TextField(controller: _qty, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: 'الكمية المتوفرة')),
        const SizedBox(height: 12),
        TextField(controller: _sizes, decoration: const InputDecoration(labelText: 'المقاسات (مفصولة بفاصلة)', hintText: 'S, M, L, XL')),
        const SizedBox(height: 12),
        TextField(controller: _colors, decoration: const InputDecoration(labelText: 'الألوان (مفصولة بفاصلة)', hintText: 'أحمر, أزرق')),
        const SizedBox(height: 12),
        StreamBuilder<QuerySnapshot>(
          stream: FirebaseFirestore.instance.collection('categories').snapshots(),
          builder: (context, snap) {
            final cats = (snap.data?.docs ?? []).map((d) => Category.fromDoc(d)).toList();
            return DropdownButtonFormField<String>(
              value: _categoryId,
              decoration: const InputDecoration(labelText: 'القسم'),
              items: cats.map((c) => DropdownMenuItem(value: c.id, child: Text(c.name))).toList(),
              onChanged: (v) {
                if (v == null || cats.isEmpty) return;
                setState(() {
                  _categoryId = v;
                  _categoryName = cats.firstWhere((c) => c.id == v).name;
                });
              },
            );
          },
        ),
        const SizedBox(height: 12),
        SwitchListTile(title: const Text('ظاهر للعملاء'), value: _visible, activeColor: kGold, onChanged: (v) => setState(() => _visible = v)),
        const SizedBox(height: 8),
        const Text('صور المنتج', style: TextStyle(fontWeight: FontWeight.bold)),
        const SizedBox(height: 8),
        Wrap(spacing: 8, runSpacing: 8, children: [
          ..._images.asMap().entries.map((e) => Stack(children: [
            ClipRRect(borderRadius: BorderRadius.circular(8), child: AdminImageView(e.value, width: 80, height: 80)),
            Positioned(top: 0, left: 0, child: GestureDetector(
              onTap: () => setState(() => _images.removeAt(e.key)),
              child: Container(padding: const EdgeInsets.all(2), decoration: const BoxDecoration(color: Colors.red, shape: BoxShape.circle), child: const Icon(Icons.close, color: Colors.white, size: 14)),
            )),
          ])),
          GestureDetector(
            onTap: _saving ? null : _pickImage,
            child: Container(width: 80, height: 80, decoration: BoxDecoration(borderRadius: BorderRadius.circular(8), border: Border.all(color: kGold.withOpacity(0.4))), child: const Icon(Icons.add_photo_alternate_outlined, color: kGold)),
          ),
        ]),
        const SizedBox(height: 24),
        SizedBox(width: double.infinity, child: ElevatedButton(
          onPressed: _saving ? null : _save,
          child: _saving
              ? const SizedBox(height: 20, width: 20, child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2))
              : const Text('حفظ'),
        )),
      ]),
    );
  }
}
''',

'admin_app/lib/screens/categories_screen.dart': r'''import 'dart:convert';
import 'dart:io';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import '../models.dart';
import '../theme.dart';
import '../widgets.dart';

class CategoriesScreen extends StatelessWidget {
  const CategoriesScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('الأقسام')),
      floatingActionButton: FloatingActionButton.extended(backgroundColor: kGold, onPressed: () => _editDialog(context, null), icon: const Icon(Icons.add), label: const Text('قسم جديد')),
      body: StreamBuilder<QuerySnapshot>(
        stream: FirebaseFirestore.instance.collection('categories').snapshots(),
        builder: (context, snap) {
          if (!snap.hasData) return const Center(child: CircularProgressIndicator(color: kGold));
          final list = snap.data!.docs.map((d) => Category.fromDoc(d)).toList()..sort((a, b) => a.order.compareTo(b.order));
          if (list.isEmpty) return const Center(child: Text('لا توجد أقسام'));
          return ListView.separated(
            padding: const EdgeInsets.all(12),
            itemCount: list.length,
            separatorBuilder: (_, __) => const SizedBox(height: 8),
            itemBuilder: (_, i) {
              final c = list[i];
              return Card(child: ListTile(
                leading: ClipRRect(borderRadius: BorderRadius.circular(8), child: AdminImageView(c.image, width: 50, height: 50)),
                title: Text(c.name, style: const TextStyle(fontWeight: FontWeight.bold)),
                subtitle: Text('الترتيب: ${c.order} ${!c.visible ? "• مخفي" : ""}'),
                trailing: Row(mainAxisSize: MainAxisSize.min, children: [
                  IconButton(icon: const Icon(Icons.edit, color: kGold), onPressed: () => _editDialog(context, c)),
                  IconButton(icon: const Icon(Icons.delete, color: Colors.red), onPressed: () async {
                    final ok = await showDialog<bool>(context: context, builder: (_) => AlertDialog(
                      title: const Text('حذف القسم؟'),
                      content: Text(c.name),
                      actions: [
                        TextButton(onPressed: () => Navigator.pop(context, false), child: const Text('إلغاء')),
                        ElevatedButton(onPressed: () => Navigator.pop(context, true), style: ElevatedButton.styleFrom(backgroundColor: Colors.red), child: const Text('حذف')),
                      ],
                    ));
                    if (ok == true) {
                      await FirebaseFirestore.instance.collection('categories').doc(c.id).delete();
                    }
                  }),
                ]),
              ));
            },
          );
        },
      ),
    );
  }

  Future<void> _editDialog(BuildContext context, Category? cat) async {
    final name = TextEditingController(text: cat?.name ?? '');
    final order = TextEditingController(text: (cat?.order ?? 0).toString());
    bool visible = cat?.visible ?? true;
    String image = cat?.image ?? '';
    bool uploading = false;

    await showDialog(context: context, builder: (_) => StatefulBuilder(
      builder: (context, setState) => AlertDialog(
        title: Text(cat == null ? 'قسم جديد' : 'تعديل القسم'),
        content: SingleChildScrollView(child: Column(mainAxisSize: MainAxisSize.min, children: [
          TextField(controller: name, decoration: const InputDecoration(labelText: 'اسم القسم')),
          const SizedBox(height: 8),
          TextField(controller: order, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: 'الترتيب')),
          const SizedBox(height: 8),
          SwitchListTile(title: const Text('ظاهر'), value: visible, activeColor: kGold, onChanged: (v) => setState(() => visible = v)),
          const SizedBox(height: 8),
          Row(children: [
            if (image.isNotEmpty) ClipRRect(borderRadius: BorderRadius.circular(8), child: AdminImageView(image, width: 60, height: 60)),
            const SizedBox(width: 8),
            TextButton.icon(
              onPressed: uploading ? null : () async {
                setState(() => uploading = true);
                try {
                  final x = await ImagePicker().pickImage(source: ImageSource.gallery, imageQuality: 40, maxWidth: 600);
                  if (x != null) {
                    final bytes = await File(x.path).readAsBytes();
                    image = 'data:image/jpeg;base64,${base64Encode(bytes)}';
                    setState(() {});
                  }
                } finally {
                  setState(() => uploading = false);
                }
              },
              icon: const Icon(Icons.image),
              label: Text(uploading ? 'جاري الرفع...' : 'اختر صورة'),
            ),
          ]),
        ])),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context), child: const Text('إلغاء')),
          ElevatedButton(onPressed: () async {
            if (name.text.trim().isEmpty) return;
            final data = {'name': name.text.trim(), 'image': image, 'order': int.tryParse(order.text.trim()) ?? 0, 'visible': visible};
            if (cat == null) {
              await FirebaseFirestore.instance.collection('categories').add(data);
            } else {
              await FirebaseFirestore.instance.collection('categories').doc(cat.id).update(data);
            }
            if (context.mounted) Navigator.pop(context);
          }, child: const Text('حفظ')),
        ],
      ),
    ));
  }
}
''',

'admin_app/lib/screens/orders_screen.dart': r'''import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import '../models.dart';
import '../theme.dart';
import 'order_detail_screen.dart';

class OrdersScreen extends StatefulWidget {
  const OrdersScreen({super.key});
  @override
  State<OrdersScreen> createState() => _OrdersScreenState();
}

class _OrdersScreenState extends State<OrdersScreen> {
  String? _filter;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('الطلبات')),
      body: Column(children: [
        SingleChildScrollView(
          scrollDirection: Axis.horizontal,
          padding: const EdgeInsets.all(8),
          child: Row(children: [
            _chip('الكل', null),
            ...orderStatusLabels.entries.map((e) => Padding(padding: const EdgeInsets.only(right: 6), child: _chip(e.value, e.key))),
          ]),
        ),
        Expanded(child: StreamBuilder<QuerySnapshot>(
          stream: FirebaseFirestore.instance.collection('orders').snapshots(),
          builder: (context, snap) {
            if (!snap.hasData) return const Center(child: CircularProgressIndicator(color: kGold));
            var list = snap.data!.docs.map((d) => Order.fromDoc(d)).toList()..sort((a, b) => b.createdAt.compareTo(a.createdAt));
            if (_filter != null) list = list.where((o) => o.status == _filter).toList();
            if (list.isEmpty) return const Center(child: Text('لا توجد طلبات'));
            return ListView.separated(
              padding: const EdgeInsets.all(12),
              itemCount: list.length,
              separatorBuilder: (_, __) => const SizedBox(height: 8),
              itemBuilder: (_, i) {
                final o = list[i];
                return Card(child: ListTile(
                  onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => OrderDetailScreen(orderId: o.id))),
                  title: Text('طلب #${o.id.substring(0, 6)} • ${o.customerName}', style: const TextStyle(fontWeight: FontWeight.bold)),
                  subtitle: Text('${o.total.toStringAsFixed(0)} ر.س • ${o.phone}'),
                  trailing: Container(
                    padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                    decoration: BoxDecoration(color: kGold.withOpacity(0.15), borderRadius: BorderRadius.circular(8)),
                    child: Text(orderStatusLabels[o.status] ?? o.status, style: const TextStyle(fontSize: 11, color: kGold, fontWeight: FontWeight.bold)),
                  ),
                ));
              },
            );
          },
        )),
      ]),
    );
  }

  Widget _chip(String label, String? value) => ChoiceChip(
    label: Text(label, style: const TextStyle(fontSize: 12)),
    selected: _filter == value,
    selectedColor: kGold.withOpacity(0.3),
    onSelected: (_) => setState(() => _filter = value),
  );
}
''',

'admin_app/lib/screens/order_detail_screen.dart': r'''import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import '../models.dart';
import '../theme.dart';
import '../widgets.dart';

class OrderDetailScreen extends StatefulWidget {
  final String orderId;
  const OrderDetailScreen({super.key, required this.orderId});
  @override
  State<OrderDetailScreen> createState() => _OrderDetailScreenState();
}

class _OrderDetailScreenState extends State<OrderDetailScreen> {
  Order? _order;
  bool _loading = true;

  @override
  void initState() { super.initState(); _load(); }

  Future<void> _load() async {
    final doc = await FirebaseFirestore.instance.collection('orders').doc(widget.orderId).get();
    if (mounted) setState(() { _order = doc.exists ? Order.fromDoc(doc) : null; _loading = false; });
  }

  Future<void> _setStatus(String status) async {
    await FirebaseFirestore.instance.collection('orders').doc(widget.orderId).update({'status': status, 'updatedAt': FieldValue.serverTimestamp()});
    if (status == 'rejected' || status == 'cancelled') {
      final o = _order;
      if (o != null && o.status != 'rejected' && o.status != 'cancelled') {
        final batch = FirebaseFirestore.instance.batch();
        for (final it in o.items) {
          batch.update(FirebaseFirestore.instance.collection('products').doc(it.productId), {
            'quantity': FieldValue.increment(it.quantity),
            'soldCount': FieldValue.increment(-it.quantity),
          });
        }
        await batch.commit();
      }
    }
    _load();
    if (mounted) ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('تم تحديث الحالة'), backgroundColor: kGold));
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('طلب #${widget.orderId.substring(0, 6)}')),
      body: _loading || _order == null
          ? const Center(child: CircularProgressIndicator(color: kGold))
          : ListView(padding: const EdgeInsets.all(16), children: [
              Card(child: Padding(padding: const EdgeInsets.all(12), child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                const Text('بيانات العميل', style: TextStyle(fontWeight: FontWeight.bold)),
                const SizedBox(height: 6),
                Text('الاسم: ${_order!.customerName}'),
                Text('الهاتف: ${_order!.phone}'),
                Text('العنوان: ${_order!.address}'),
                const SizedBox(height: 6),
                Text('وسيلة الدفع: ${_order!.paymentMethodName}'),
              ]))),
              const SizedBox(height: 12),
              const Text('المنتجات', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
              const SizedBox(height: 8),
              ..._order!.items.map((it) => Card(child: ListTile(
                leading: ClipRRect(borderRadius: BorderRadius.circular(8), child: AdminImageView(it.image, width: 50, height: 50)),
                title: Text(it.name),
                subtitle: Text('${[it.size, it.color].where((e) => e.isNotEmpty).join(" • ")} • الكمية: ${it.quantity}'),
                trailing: Text('${(it.price * it.quantity).toStringAsFixed(0)} ر.س', style: const TextStyle(color: kGold, fontWeight: FontWeight.bold)),
              ))),
              const SizedBox(height: 12),
              Card(color: kGold.withOpacity(0.1), child: Padding(padding: const EdgeInsets.all(16), child: Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
                const Text('الإجمالي', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
                Text('${_order!.total.toStringAsFixed(0)} ر.س', style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 18, color: kGold)),
              ]))),
              if (_order!.paymentProofUrl != null) ...[
                const SizedBox(height: 12),
                const Text('إثبات الدفع', style: TextStyle(fontWeight: FontWeight.bold)),
                const SizedBox(height: 8),
                ClipRRect(borderRadius: BorderRadius.circular(12), child: AdminImageView(_order!.paymentProofUrl!, height: 250)),
              ],
              const SizedBox(height: 16),
              const Text('تحديث الحالة', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
              const SizedBox(height: 8),
              Wrap(spacing: 8, runSpacing: 8, children: orderStatusLabels.entries.map((e) => ElevatedButton(
                onPressed: _order!.status == e.key ? null : () => _setStatus(e.key),
                style: ElevatedButton.styleFrom(
                  backgroundColor: _order!.status == e.key ? kGold : Colors.white,
                  foregroundColor: _order!.status == e.key ? Colors.white : kGold,
                  side: const BorderSide(color: kGold),
                ),
                child: Text(e.value),
              )).toList()),
            ]),
    );
  }
}
''',

'admin_app/lib/screens/customers_screen.dart': r'''import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import '../models.dart';
import '../theme.dart';

class CustomersScreen extends StatefulWidget {
  const CustomersScreen({super.key});
  @override
  State<CustomersScreen> createState() => _CustomersScreenState();
}

class _CustomersScreenState extends State<CustomersScreen> {
  String _q = '';
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('العملاء')),
      body: Column(children: [
        Padding(padding: const EdgeInsets.all(12), child: TextField(
          decoration: const InputDecoration(hintText: 'ابحث بالاسم أو الهاتف', prefixIcon: Icon(Icons.search)),
          onChanged: (v) => setState(() => _q = v.trim()),
        )),
        Expanded(child: StreamBuilder<QuerySnapshot>(
          stream: FirebaseFirestore.instance.collection('users').snapshots(),
          builder: (context, snap) {
            if (!snap.hasData) return const Center(child: CircularProgressIndicator(color: kGold));
            var list = snap.data!.docs.map((d) => Customer.fromDoc(d)).toList();
            if (_q.isNotEmpty) list = list.where((c) => c.name.contains(_q) || c.phone.contains(_q)).toList();
            if (list.isEmpty) return const Center(child: Text('لا يوجد عملاء'));
            return ListView.separated(
              padding: const EdgeInsets.symmetric(horizontal: 12),
              itemCount: list.length,
              separatorBuilder: (_, __) => const SizedBox(height: 8),
              itemBuilder: (_, i) => Card(child: ListTile(
                leading: const CircleAvatar(backgroundColor: kCream2, child: Icon(Icons.person, color: kGold)),
                title: Text(list[i].name, style: const TextStyle(fontWeight: FontWeight.bold)),
                subtitle: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text('📱 ${list[i].phone}'),
                  Text('📍 ${list[i].address}', maxLines: 2, overflow: TextOverflow.ellipsis),
                ]),
                onTap: () => _showOrders(context, list[i]),
              )),
            );
          },
        )),
      ]),
    );
  }

  void _showOrders(BuildContext context, Customer c) {
    showModalBottomSheet(context: context, builder: (_) => SizedBox(
      height: 400,
      child: Column(children: [
        Padding(padding: const EdgeInsets.all(16), child: Text('طلبات ${c.name}', style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16))),
        Expanded(child: StreamBuilder<QuerySnapshot>(
          stream: FirebaseFirestore.instance.collection('orders').snapshots(),
          builder: (context, snap) {
            if (!snap.hasData) return const Center(child: CircularProgressIndicator(color: kGold));
            final orders = snap.data!.docs.map((d) => Order.fromDoc(d)).where((o) => o.userId == c.id).toList();
            if (orders.isEmpty) return const Center(child: Text('لا توجد طلبات'));
            return ListView.builder(
              itemCount: orders.length,
              itemBuilder: (_, i) => ListTile(
                title: Text('طلب #${orders[i].id.substring(0, 6)}'),
                subtitle: Text(orderStatusLabels[orders[i].status] ?? orders[i].status),
                trailing: Text('${orders[i].total.toStringAsFixed(0)} ر.س'),
              ),
            );
          },
        )),
      ]),
    ));
  }
}
''',

'admin_app/lib/screens/payment_methods_screen.dart': r'''import 'dart:convert';
import 'dart:io';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import '../models.dart';
import '../theme.dart';
import '../widgets.dart';

class PaymentMethodsScreen extends StatelessWidget {
  const PaymentMethodsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('وسائل الدفع')),
      floatingActionButton: FloatingActionButton.extended(backgroundColor: kGold, onPressed: () => _editDialog(context, null), icon: const Icon(Icons.add), label: const Text('وسيلة جديدة')),
      body: StreamBuilder<QuerySnapshot>(
        stream: FirebaseFirestore.instance.collection('payment_methods').snapshots(),
        builder: (context, snap) {
          if (!snap.hasData) return const Center(child: CircularProgressIndicator(color: kGold));
          final list = snap.data!.docs.map((d) => PaymentMethod.fromDoc(d)).toList()..sort((a, b) => a.order.compareTo(b.order));
          if (list.isEmpty) return const Center(child: Text('لا توجد وسائل دفع'));
          return ListView.separated(
            padding: const EdgeInsets.all(12),
            itemCount: list.length,
            separatorBuilder: (_, __) => const SizedBox(height: 8),
            itemBuilder: (_, i) {
              final m = list[i];
              return Card(child: ListTile(
                leading: ClipRRect(borderRadius: BorderRadius.circular(8), child: AdminImageView(m.image, width: 50, height: 50)),
                title: Text(m.name, style: const TextStyle(fontWeight: FontWeight.bold)),
                subtitle: Text('${m.accountNumber} - ${m.accountHolder} ${!m.active ? "• موقوف" : ""}'),
                trailing: PopupMenuButton<String>(
                  onSelected: (v) async {
                    if (v == 'edit') _editDialog(context, m);
                    else if (v == 'toggle') {
                      await FirebaseFirestore.instance.collection('payment_methods').doc(m.id).update({'active': !m.active});
                    } else if (v == 'delete') {
                      final ok = await showDialog<bool>(context: context, builder: (_) => AlertDialog(
                        title: const Text('حذف الوسيلة؟'),
                        actions: [
                          TextButton(onPressed: () => Navigator.pop(context, false), child: const Text('إلغاء')),
                          ElevatedButton(onPressed: () => Navigator.pop(context, true), style: ElevatedButton.styleFrom(backgroundColor: Colors.red), child: const Text('حذف')),
                        ],
                      ));
                      if (ok == true) {
                        await FirebaseFirestore.instance.collection('payment_methods').doc(m.id).delete();
                      }
                    }
                  },
                  itemBuilder: (_) => [
                    const PopupMenuItem(value: 'edit', child: Text('تعديل')),
                    PopupMenuItem(value: 'toggle', child: Text(m.active ? 'إيقاف' : 'تفعيل')),
                    const PopupMenuItem(value: 'delete', child: Text('حذف', style: TextStyle(color: Colors.red))),
                  ],
                ),
              ));
            },
          );
        },
      ),
    );
  }

  Future<void> _editDialog(BuildContext context, PaymentMethod? m) async {
    final name = TextEditingController(text: m?.name ?? '');
    final accNum = TextEditingController(text: m?.accountNumber ?? '');
    final holder = TextEditingController(text: m?.accountHolder ?? '');
    final order = TextEditingController(text: (m?.order ?? 0).toString());
    bool active = m?.active ?? true;
    String image = m?.image ?? '';

    await showDialog(context: context, builder: (_) => StatefulBuilder(
      builder: (context, setState) => AlertDialog(
        title: Text(m == null ? 'وسيلة جديدة' : 'تعديل الوسيلة'),
        content: SingleChildScrollView(child: Column(mainAxisSize: MainAxisSize.min, children: [
          TextField(controller: name, decoration: const InputDecoration(labelText: 'الاسم (مثل: بنك الراجحي)')),
          const SizedBox(height: 8),
          TextField(controller: accNum, decoration: const InputDecoration(labelText: 'رقم الحساب/المحفظة')),
          const SizedBox(height: 8),
          TextField(controller: holder, decoration: const InputDecoration(labelText: 'اسم صاحب الحساب')),
          const SizedBox(height: 8),
          TextField(controller: order, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: 'الترتيب')),
          SwitchListTile(title: const Text('مفعّلة'), value: active, activeColor: kGold, onChanged: (v) => setState(() => active = v)),
          Row(children: [
            if (image.isNotEmpty) ClipRRect(borderRadius: BorderRadius.circular(8), child: AdminImageView(image, width: 60, height: 60)),
            const SizedBox(width: 8),
            TextButton.icon(
              onPressed: () async {
                final x = await ImagePicker().pickImage(source: ImageSource.gallery, imageQuality: 40, maxWidth: 600);
                if (x != null) {
                  final bytes = await File(x.path).readAsBytes();
                  image = 'data:image/jpeg;base64,${base64Encode(bytes)}';
                  setState(() {});
                }
              },
              icon: const Icon(Icons.image),
              label: const Text('صورة'),
            ),
          ]),
        ])),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context), child: const Text('إلغاء')),
          ElevatedButton(onPressed: () async {
            if (name.text.trim().isEmpty || accNum.text.trim().isEmpty) return;
            final data = {
              'name': name.text.trim(),
              'accountNumber': accNum.text.trim(),
              'accountHolder': holder.text.trim(),
              'image': image,
              'order': int.tryParse(order.text.trim()) ?? 0,
              'active': active,
            };
            if (m == null) {
              await FirebaseFirestore.instance.collection('payment_methods').add(data);
            } else {
              await FirebaseFirestore.instance.collection('payment_methods').doc(m.id).update(data);
            }
            if (context.mounted) Navigator.pop(context);
          }, child: const Text('حفظ')),
        ],
      ),
    ));
  }
}
''',

'admin_app/lib/screens/banners_screen.dart': r'''import 'dart:convert';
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
            padding: const EdgeInsets.all(12),
            itemCount: list.length,
            separatorBuilder: (_, __) => const SizedBox(height: 8),
            itemBuilder: (_, i) {
              final b = list[i];
              return Card(child: Column(children: [
                AspectRatio(aspectRatio: 2.5, child: ClipRRect(borderRadius: const BorderRadius.vertical(top: Radius.circular(14)), child: AdminImageView(b.image))),
                ListTile(
                  title: Text(b.title.isEmpty ? 'بدون عنوان' : b.title, style: const TextStyle(fontWeight: FontWeight.bold)),
                  subtitle: Text('ترتيب: ${b.order} • ${b.active ? "نشط" : "موقوف"}'),
                  trailing: Row(mainAxisSize: MainAxisSize.min, children: [
                    IconButton(icon: const Icon(Icons.edit, color: kGold), onPressed: () => _editDialog(context, b)),
                    IconButton(icon: const Icon(Icons.delete, color: Colors.red), onPressed: () async {
                      await FirebaseFirestore.instance.collection('banners').doc(b.id).delete();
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
    bool active = b?.active ?? true;
    String image = b?.image ?? '';
    bool uploading = false;

    await showDialog(context: context, builder: (_) => StatefulBuilder(
      builder: (context, setState) => AlertDialog(
        title: Text(b == null ? 'بنر جديد' : 'تعديل البنر'),
        content: SingleChildScrollView(child: Column(mainAxisSize: MainAxisSize.min, children: [
          TextField(controller: title, decoration: const InputDecoration(labelText: 'العنوان (اختياري)')),
          const SizedBox(height: 8),
          TextField(controller: order, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: 'الترتيب')),
          SwitchListTile(title: const Text('نشط'), value: active, activeColor: kGold, onChanged: (v) => setState(() => active = v)),
          const SizedBox(height: 8),
          Row(children: [
            if (image.isNotEmpty) ClipRRect(borderRadius: BorderRadius.circular(8), child: AdminImageView(image, width: 80, height: 50)),
            const SizedBox(width: 8),
            TextButton.icon(
              onPressed: uploading ? null : () async {
                setState(() => uploading = true);
                try {
                  final x = await ImagePicker().pickImage(source: ImageSource.gallery, imageQuality: 40, maxWidth: 800);
                  if (x != null) {
                    final bytes = await File(x.path).readAsBytes();
                    image = 'data:image/jpeg;base64,${base64Encode(bytes)}';
                    setState(() {});
                  }
                } finally {
                  setState(() => uploading = false);
                }
              },
              icon: const Icon(Icons.image),
              label: Text(uploading ? 'جاري الرفع...' : 'اختر صورة'),
            ),
          ]),
        ])),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context), child: const Text('إلغاء')),
          ElevatedButton(onPressed: () async {
            if (image.isEmpty) return;
            final data = {'title': title.text.trim(), 'image': image, 'order': int.tryParse(order.text.trim()) ?? 0, 'active': active};
            if (b == null) {
              await FirebaseFirestore.instance.collection('banners').add(data);
            } else {
              await FirebaseFirestore.instance.collection('banners').doc(b.id).update(data);
            }
            if (context.mounted) Navigator.pop(context);
          }, child: const Text('حفظ')),
        ],
      ),
    ));
  }
}
''',

'admin_app/lib/screens/notifications_screen.dart': r'''import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';
import '../theme.dart';

class NotificationsScreen extends StatefulWidget {
  const NotificationsScreen({super.key});
  @override
  State<NotificationsScreen> createState() => _NotificationsScreenState();
}

class _NotificationsScreenState extends State<NotificationsScreen> {
  final _title = TextEditingController();
  final _body = TextEditingController();
  bool _toAll = true;
  bool _sending = false;

  Future<void> _send() async {
    if (_title.text.trim().isEmpty || _body.text.trim().isEmpty) return;
    setState(() => _sending = true);
    try {
      await FirebaseFirestore.instance.collection('notifications').add({
        'title': _title.text.trim(),
        'body': _body.text.trim(),
        'target': _toAll ? 'all' : 'specific',
        'userIds': [],
        'createdAt': FieldValue.serverTimestamp(),
      });
      _title.clear(); _body.clear();
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('تم إرسال الإشعار'), backgroundColor: kGold));
    } finally {
      if (mounted) setState(() => _sending = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('الإشعارات')),
      body: ListView(padding: const EdgeInsets.all(16), children: [
        TextField(controller: _title, decoration: const InputDecoration(labelText: 'عنوان الإشعار')),
        const SizedBox(height: 12),
        TextField(controller: _body, maxLines: 4, decoration: const InputDecoration(labelText: 'نص الإشعار')),
        const SizedBox(height: 12),
        SwitchListTile(title: const Text('إرسال لجميع العملاء'), subtitle: const Text('يمكن تخصيصه لاحقاً لفئة محددة'), value: _toAll, activeColor: kGold, onChanged: (v) => setState(() => _toAll = v)),
        const SizedBox(height: 16),
        SizedBox(width: double.infinity, child: ElevatedButton.icon(
          onPressed: _sending ? null : _send,
          icon: _sending ? const SizedBox(height: 16, width: 16, child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2)) : const Icon(Icons.send),
          label: const Text('إرسال'),
        )),
        const SizedBox(height: 24),
        const Text('الإشعارات السابقة', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
        const SizedBox(height: 8),
        StreamBuilder<QuerySnapshot>(
          stream: FirebaseFirestore.instance.collection('notifications').snapshots(),
          builder: (context, snap) {
            if (!snap.hasData) return const Center(child: CircularProgressIndicator(color: kGold));
            final list = snap.data!.docs.toList().reversed.take(20).toList();
            if (list.isEmpty) return const Text('لا توجد إشعارات سابقة');
            return Column(children: list.map((d) {
              final m = d.data() as Map<String, dynamic>;
              return Card(child: ListTile(leading: const Icon(Icons.notifications, color: kGold), title: Text(m['title'] ?? ''), subtitle: Text(m['body'] ?? '')));
            }).toList());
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
print(f'✅ admin part 2: {len(FILES)} screens')
