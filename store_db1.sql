-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Máy chủ: 127.0.0.1
-- Thời gian đã tạo: Th4 23, 2026 lúc 08:16 AM
-- Phiên bản máy phục vụ: 10.4.32-MariaDB
-- Phiên bản PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Cơ sở dữ liệu: `store_db`
--

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `categories`
--

CREATE TABLE `categories` (
  `id` int(11) NOT NULL,
  `name` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `categories`
--

INSERT INTO `categories` (`id`, `name`) VALUES
(1, 'Đồ ăn nhanh'),
(2, 'Bánh kẹo'),
(3, 'Đồ ăn vặt'),
(4, 'Đồ uống'),
(5, 'Tráng miệng');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `customers`
--

CREATE TABLE `customers` (
  `id` int(11) NOT NULL,
  `name` varchar(255) NOT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `points` int(11) DEFAULT 0,
  `total_spent` double DEFAULT 0,
  `created_date` varchar(50) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `customers`
--

INSERT INTO `customers` (`id`, `name`, `phone`, `points`, `total_spent`, `created_date`) VALUES
(1, 'Nguyễn Văn A', '0912345678', 250, 250000, '2026-04-23T10:48:26.924062'),
(2, 'Trần Thị B', '0987654321', 100, 100000, '2026-04-23T10:48:26.924069'),
(3, 'ttt', '0392183833', 0, 1185000, '2026-04-23T10:49:02.178573');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `employees`
--

CREATE TABLE `employees` (
  `id` int(11) NOT NULL,
  `name` varchar(255) NOT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `position` varchar(100) DEFAULT NULL,
  `created_date` varchar(50) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `employees`
--

INSERT INTO `employees` (`id`, `name`, `phone`, `position`, `created_date`) VALUES
(1, 'Lê Văn C', '0911111111', 'Nhân viên bán', '2026-04-23T10:48:26.926936'),
(2, 'Phạm Thị D', '0922222222', 'Quản lý kho', '2026-04-23T10:48:26.926941');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `inventory`
--

CREATE TABLE `inventory` (
  `id` int(11) NOT NULL,
  `product_id` int(11) NOT NULL,
  `quantity` int(11) DEFAULT 0,
  `entry_date` varchar(50) DEFAULT NULL,
  `expiry_date` varchar(50) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `inventory`
--

INSERT INTO `inventory` (`id`, `product_id`, `quantity`, `entry_date`, `expiry_date`) VALUES
(1, 1, 10, '2026-04-23', '2026-05-23'),
(2, 2, 99, '2026-04-23', '2026-06-22'),
(3, 3, 74, '2026-04-23', '2026-07-22'),
(4, 4, 199, '2026-04-23', '2026-06-07'),
(7, 5, 8, '2026-04-23', '2026-05-23'),
(8, 1, 10, '2026-04-23', '2026-05-23');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `products`
--

CREATE TABLE `products` (
  `id` int(11) NOT NULL,
  `name` varchar(255) NOT NULL,
  `category` int(11) DEFAULT NULL,
  `buy_price` double DEFAULT 0,
  `sell_price` double DEFAULT 0,
  `expiry_date` varchar(50) DEFAULT NULL,
  `is_combo` tinyint(1) DEFAULT 0,
  `combo_items` text DEFAULT NULL,
  `created_date` varchar(50) DEFAULT NULL,
  `image_path` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `products`
--

INSERT INTO `products` (`id`, `name`, `category`, `buy_price`, `sell_price`, `expiry_date`, `is_combo`, `combo_items`, `created_date`, `image_path`) VALUES
(1, 'Trà sữa Đài Loan', 1, 12000, 25000, '2026-05-23', 0, '[]', '2026-04-23T10:48:26.910970', 'D:/dowload/aa/iloveimg-converted/1.jpg'),
(2, 'Bánh tráng nước mắm', 2, 10000, 15000, '2026-06-22', 0, '[]', '2026-04-23T10:48:26.910980', 'D:/dowload/aa/iloveimg-converted/2.jpg'),
(3, 'Snack khoai tây', 3, 5000, 12000, '2026-07-22', 0, '[]', '2026-04-23T10:48:26.910985', 'D:/dowload/aa/iloveimg-converted/3.jpg'),
(4, 'Topping boba', 4, 3000, 8000, '2026-06-07', 0, '[]', '2026-04-23T10:48:26.910989', 'D:/dowload/aa/iloveimg-converted/4.jpg'),
(5, 'Combo trà sữa + bánh tráng', 3, 20000, 38000, '2026-05-23', 1, '[1, 2]', '2026-04-23T10:48:26.910994', 'D:/dowload/aa/iloveimg-converted/5.jpg');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `sales`
--

CREATE TABLE `sales` (
  `id` int(11) NOT NULL,
  `sale_date` varchar(50) DEFAULT NULL,
  `customer_id` int(11) DEFAULT NULL,
  `employee_id` int(11) DEFAULT NULL,
  `user_id` int(11) DEFAULT NULL,
  `discount` double DEFAULT 0,
  `points_used` int(11) DEFAULT 0,
  `total_amount` double DEFAULT 0,
  `status` varchar(20) DEFAULT 'completed'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `sales`
--

INSERT INTO `sales` (`id`, `sale_date`, `customer_id`, `employee_id`, `user_id`, `discount`, `points_used`, `total_amount`, `status`) VALUES
(1, '2026-04-22T10:48:26.929744', 1, 1, 2, 0, 0, 65000, 'completed'),
(2, '2026-04-23T10:49:44.648084', 3, NULL, 3, 0, 0, 50000, 'completed'),
(3, '2026-04-23T10:57:23.565083', 3, NULL, 3, 5000, 5, 45000, 'approved'),
(4, '2026-04-23T10:57:31.493525', 3, NULL, 3, 5000, 5, 45000, 'approved'),
(5, '2026-04-23T10:57:44.101371', 3, NULL, 3, 5000, 5, 45000, 'approved'),
(6, '2026-04-23T10:59:25.652948', 3, NULL, 3, 0, 0, 125000, 'approved'),
(7, '2026-04-23T11:00:06.652907', 3, NULL, 3, 14000, 14, 11000, 'approved'),
(8, '2026-04-23T11:00:09.324458', 3, NULL, 3, 14000, 14, 11000, 'approved'),
(9, '2026-04-23T11:00:18.284073', 3, NULL, 3, 14000, 14, 11000, 'approved'),
(10, '2026-04-23T11:03:21.315523', 3, NULL, 3, 0, 0, 300000, 'approved'),
(11, '2026-04-23T11:03:38.772131', 3, NULL, 3, 5000, 5, 45000, 'approved'),
(12, '2026-04-23T11:05:51.682064', 3, NULL, 3, 4000, 4, 46000, 'approved'),
(13, '2026-04-23T11:11:28.481047', 3, NULL, 3, 0, 0, 450000, 'approved'),
(14, '2026-04-23T11:27:01.899601', 3, NULL, 3, 0, 0, 38000, 'pending'),
(15, '2026-04-23T11:27:23.669920', 3, NULL, 3, 0, 0, 98000, 'cancelled'),
(16, '2026-04-23T13:11:38.826445', 3, NULL, 3, 49000, 49, 1000, 'completed');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `sale_items`
--

CREATE TABLE `sale_items` (
  `id` int(11) NOT NULL,
  `sale_id` int(11) NOT NULL,
  `product_id` int(11) NOT NULL,
  `quantity` int(11) DEFAULT 0,
  `price` double DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `sale_items`
--

INSERT INTO `sale_items` (`id`, `sale_id`, `product_id`, `quantity`, `price`) VALUES
(1, 1, 1, 2, 25000),
(2, 1, 2, 1, 15000),
(3, 2, 1, 2, 25000),
(4, 3, 1, 2, 25000),
(5, 4, 1, 2, 25000),
(6, 5, 1, 2, 25000),
(7, 6, 1, 5, 25000),
(8, 7, 1, 1, 25000),
(9, 8, 1, 1, 25000),
(10, 9, 1, 1, 25000),
(11, 10, 1, 12, 25000),
(12, 11, 1, 2, 25000),
(13, 12, 1, 2, 25000),
(14, 13, 1, 18, 25000),
(15, 14, 5, 1, 38000),
(16, 15, 1, 1, 25000),
(17, 15, 2, 1, 15000),
(18, 15, 3, 1, 12000),
(19, 15, 4, 1, 8000),
(20, 15, 5, 1, 38000),
(21, 16, 1, 2, 25000);

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `users`
--

CREATE TABLE `users` (
  `id` int(11) NOT NULL,
  `username` varchar(50) NOT NULL,
  `password` varchar(255) NOT NULL,
  `full_name` varchar(255) NOT NULL,
  `role` varchar(50) DEFAULT 'admin',
  `customer_id` int(11) DEFAULT NULL,
  `created_date` varchar(50) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `users`
--

INSERT INTO `users` (`id`, `username`, `password`, `full_name`, `role`, `customer_id`, `created_date`) VALUES
(1, 'admin', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'Quản trị viên', 'admin', NULL, '2026-04-23T10:48:26.938355'),
(2, 'user', '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918', 'Khách hàng mẫu', 'user', 2, '2026-04-23T10:48:26.939541'),
(3, 'ttt', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'ttt', 'user', 3, '2026-04-23T10:49:02.184108');

--
-- Chỉ mục cho các bảng đã đổ
--

--
-- Chỉ mục cho bảng `categories`
--
ALTER TABLE `categories`
  ADD PRIMARY KEY (`id`);

--
-- Chỉ mục cho bảng `customers`
--
ALTER TABLE `customers`
  ADD PRIMARY KEY (`id`);

--
-- Chỉ mục cho bảng `employees`
--
ALTER TABLE `employees`
  ADD PRIMARY KEY (`id`);

--
-- Chỉ mục cho bảng `inventory`
--
ALTER TABLE `inventory`
  ADD PRIMARY KEY (`id`);

--
-- Chỉ mục cho bảng `products`
--
ALTER TABLE `products`
  ADD PRIMARY KEY (`id`);

--
-- Chỉ mục cho bảng `sales`
--
ALTER TABLE `sales`
  ADD PRIMARY KEY (`id`);

--
-- Chỉ mục cho bảng `sale_items`
--
ALTER TABLE `sale_items`
  ADD PRIMARY KEY (`id`);

--
-- Chỉ mục cho bảng `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`);

--
-- AUTO_INCREMENT cho các bảng đã đổ
--

--
-- AUTO_INCREMENT cho bảng `categories`
--
ALTER TABLE `categories`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT cho bảng `customers`
--
ALTER TABLE `customers`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT cho bảng `employees`
--
ALTER TABLE `employees`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT cho bảng `inventory`
--
ALTER TABLE `inventory`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- AUTO_INCREMENT cho bảng `products`
--
ALTER TABLE `products`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT cho bảng `sales`
--
ALTER TABLE `sales`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=17;

--
-- AUTO_INCREMENT cho bảng `sale_items`
--
ALTER TABLE `sale_items`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=22;

--
-- AUTO_INCREMENT cho bảng `users`
--
ALTER TABLE `users`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
